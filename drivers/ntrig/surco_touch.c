// SPDX-License-Identifier: GPL-2.0
/* Surco PHJ00. Passive report reader, no firmware or vendor commands.
 * Wire format: Koshu/thinkpad_tablet_jb_kernel, drivers/hid/ntrig_low_msg.h
 * and ntrig_spi.c, commit 271082d9581abcedf2ccbb0981ab8f375c457376.
 */
#include <linux/module.h>
#include <linux/spi/spi.h>
#include <linux/gpio/consumer.h>
#include <linux/delay.h>
#include <linux/input/mt.h>
#include <asm/unaligned.h>

struct panel {
	struct spi_device *spi;
	struct input_dev *input;
	struct gpio_desc *power, *oe, *ready;
	struct delayed_work work;
	struct mutex lock;
	bool opened, enabled, running;
	unsigned int len, used;
	u8 frame[264], tx[264] __aligned(64), rx[264] __aligned(64);
};

static void report(struct panel *p, const u8 *m, unsigned int len)
{
	int i, n, slot, max = (m[3] & 0x80) ? 10 : 6;
	struct input_dev *in = p->input;

	if (max == 10)
		p->len = 264;
	if (m[4] != 1 || m[5] != 3 || len < 10 + 15 * max)
		return;
	n = m[9 + 15 * max];
	if (n > max)
		return;
	for (i = 0; i < n; i++) {
		const u8 *f = m + 9 + i * 15;
		int x = get_unaligned_le16(f + 3);
		int y = get_unaligned_le16(f + 5);

		/* Bit 0 is tip contact. Vendor byte 11 stays set during a drag. */
		if (!(f[0] & 1) || f[13] || x > 9600 || y > 7200)
			continue;
		slot = input_mt_get_slot_by_key(in, get_unaligned_le16(f + 1));
		if (slot < 0)
			continue;
		input_mt_slot(in, slot);
		input_mt_report_slot_state(in, MT_TOOL_FINGER, true);
		input_report_abs(in, ABS_MT_POSITION_X, x);
		input_report_abs(in, ABS_MT_POSITION_Y, y);
	}
	input_mt_sync_frame(in);
	input_sync(in);
}

/* Preserve split packets and recover at the next signature. */
static void consume(struct panel *p, u8 byte)
{
	static const u8 sig[] = {0xa5, 0x5a, 0xe7, 0x7e};
	unsigned int len;

	if (p->used < 4 && byte != sig[p->used]) {
		p->used = (byte == sig[0]);
		return;
	}
	p->frame[p->used++] = byte;
	if (p->used < 7)
		return;
	len = get_unaligned_le16(p->frame + 5);
	if (len < 6 || len > 256) {
		p->used = 0;
	} else if (p->used == len + 4) {
		report(p, p->frame + 4, len);
		p->used = 0;
	}
}

static void poll_panel(struct work_struct *work)
{
	struct panel *p = container_of(to_delayed_work(work), struct panel, work);
	unsigned int i, delay = 8;
	int count;

	for (count = 0; count < 4; count++) {
		struct spi_transfer t = {
			.tx_buf = p->tx, .rx_buf = p->rx, .len = p->len,
		};
		if (!p->used && gpiod_get_value_cansleep(p->ready) <= 0)
			break;
		if (spi_sync_transfer(p->spi, &t, 1)) {
			dev_warn_ratelimited(&p->spi->dev, "SPI read failed\n");
			delay = 250;
			p->used = 0;
			break;
		}
		for (i = 0; i < t.len; i++)
			consume(p, p->rx[i]);
	}
	schedule_delayed_work(&p->work, msecs_to_jiffies(delay));
}

/* Keep the evdev node stable across button presses. */
static void update_panel(struct panel *p)
{
	bool run = p->opened && p->enabled;

	if (run == p->running)
		return;
	if (run) {
		p->len = 136;
		p->used = 0;
		gpiod_set_value_cansleep(p->power, 1);
		msleep(500);
		gpiod_set_value_cansleep(p->oe, 1);
		schedule_delayed_work(&p->work, msecs_to_jiffies(50));
	} else {
		cancel_delayed_work_sync(&p->work);
		input_mt_sync_frame(p->input);
		input_sync(p->input);
		gpiod_set_value_cansleep(p->oe, 0);
		gpiod_set_value_cansleep(p->power, 0);
	}
	p->running = run;
}

static int panel_open(struct input_dev *in)
{
	struct panel *p = input_get_drvdata(in);

	mutex_lock(&p->lock);
	p->opened = true;
	update_panel(p);
	mutex_unlock(&p->lock);
	return 0;
}

static void panel_close(struct input_dev *in)
{
	struct panel *p = input_get_drvdata(in);

	mutex_lock(&p->lock);
	p->opened = false;
	update_panel(p);
	mutex_unlock(&p->lock);
}

static ssize_t touch_enabled_show(struct device *dev,
		struct device_attribute *attr, char *buf)
{
	struct panel *p = dev_get_drvdata(dev);

	return sprintf(buf, "%d\n", READ_ONCE(p->enabled));
}

static ssize_t touch_enabled_store(struct device *dev,
		struct device_attribute *attr, const char *buf, size_t count)
{
	struct panel *p = dev_get_drvdata(dev);
	bool value;
	int err = kstrtobool(buf, &value);

	if (err)
		return err;
	mutex_lock(&p->lock);
	WRITE_ONCE(p->enabled, value);
	update_panel(p);
	mutex_unlock(&p->lock);
	return count;
}
static DEVICE_ATTR_RW(touch_enabled);

static int panel_remove(struct spi_device *spi)
{
	device_remove_file(&spi->dev, &dev_attr_touch_enabled);
	return 0;
}

static int panel_probe(struct spi_device *spi)
{
	struct device *dev = &spi->dev;
	struct panel *p = devm_kzalloc(dev, sizeof(*p), GFP_KERNEL);
	struct input_dev *in;
	int err;

	if (!p)
		return -ENOMEM;
	p->spi = spi;
	mutex_init(&p->lock);
	p->enabled = true;
	spi_set_drvdata(spi, p);
	p->ready = devm_gpiod_get(dev, "ready", GPIOD_IN);
	if (IS_ERR(p->ready))
		return PTR_ERR(p->ready);
	p->oe = devm_gpiod_get(dev, "oe", GPIOD_OUT_LOW);
	if (IS_ERR(p->oe))
		return PTR_ERR(p->oe);
	p->power = devm_gpiod_get(dev, "power", GPIOD_OUT_LOW);
	if (IS_ERR(p->power))
		return PTR_ERR(p->power);
	memset(p->tx, 0xff, sizeof(p->tx));
	INIT_DELAYED_WORK(&p->work, poll_panel);
	in = devm_input_allocate_device(dev);
	if (!in)
		return -ENOMEM;
	p->input = in;
	input_set_drvdata(in, p);
	in->name = "Surco N-Trig Touch";
	in->id.bustype = BUS_SPI;
	in->open = panel_open;
	in->close = panel_close;
	input_set_abs_params(in, ABS_MT_POSITION_X, 0, 9600, 0, 0);
	input_set_abs_params(in, ABS_MT_POSITION_Y, 0, 7200, 0, 0);
	err = input_mt_init_slots(in, 10, INPUT_MT_DIRECT | INPUT_MT_DROP_UNUSED);
	if (!err)
		err = input_register_device(in);
	return err ? err : device_create_file(dev, &dev_attr_touch_enabled);
}

static const struct of_device_id ids[] = {
	{ .compatible = "surco,ntrig-spi" }, {}
};
MODULE_DEVICE_TABLE(of, ids);
static struct spi_driver panel_driver = {
	.driver = { .name = "surco_touch", .of_match_table = ids },
	.probe = panel_probe,
	.remove = panel_remove,
};
module_spi_driver(panel_driver);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Surco experimental N-Trig SPI touchscreen");
