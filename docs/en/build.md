# Surco — Build notes and SD layout

[Home](../../README.md) · [Español](../es/build.md) · [Boot](boot.md)

These notes describe the working configuration. The helper scripts consolidate several manual builds. A clean end-to-end rebuild and a second board test are still pending.

## Pin the inputs

[Source lock](../../config/sources.tsv) records the exact revisions. Keep the Linux checkout on a case-sensitive filesystem, for example a Linux Docker volume. Some kernel paths differ only by case. On the Mac, avoid treating those filesystem collisions as changes to the port.

- Apply [the macOS compatibility patch](../../patches/tegrarcm-macos.patch) to NVIDIA tegrarcm at the recorded revision. It provides the missing error helper. Follow that checkout’s build instructions.
- [The U-Boot patch](../../patches/u-boot.patch) records the local build changes for the Tegra fork. Our build targeted Ventana. We loaded the combined `u-boot-tegra.bin` as `u-boot-phj00.bin`. Keep the matching SPL. Validate the exact board BCT independently.
- [The Linux patch](../../patches/linux.patch) moves the ARM compiler flag earlier and sets the USB controller to peripheral mode. The helper applies it in scratch space.

## Kernel and modules

The reference environment was Ubuntu 22.04 with GCC 11 for ARM hard float. In a Linux build environment, from the project root:

```sh
apt-get install git make build-essential gcc-arm-linux-gnueabihf bc bison flex libelf-dev libssl-dev kmod cpio file u-boot-tools
export LINUX_TREE=/path/to/dpavlin-linux
bash tools/build-kernel.sh baseline
```

The checkout needs the commit in the source lock. The script builds from a Git archive, leaving the checkout untouched. Use `bt1` instead of `baseline` for the [Bluetooth experiment](hardware.md). Its extra DTB is named `phj00-bt.dtb`. Keep the known-good kernel and DTB available together. The module directory must match `uname -r` exactly. A suffix mismatch kept our original Wi-Fi module from loading.

## SD used in the test

The DOS partition table uses 512-byte sectors. This is a record of the tested layout, not a disk writer.

| Partition | Start sector | Sectors | Label | Format |
| --- | ---: | ---: | --- | --- |
| 1, bootable | 2048 | 262144 | PHJ00BOOT | ext2 |
| 2 | 264192 | 2881536 | PHJ00ROOT | ext4 |

Build a Debian Bookworm armhf root with debootstrap and ARM emulation if needed. Include systemd-sysv, udev, dbus, e2fsprogs, kmod, iproute2, ca-certificates, wpasupplicant and firmware-brcm80211 from Debian, with non-free-firmware enabled. Copy the staged modules into the root, use [fstab](../../config/fstab), configure a local account and enable serial-getty@ttyGS0.service. Avoid preset passwords and private credentials in images.

The first partition holds `zImage`, `tegra20-ventana.dtb`, `boot.scr` and `phj00-maint-initramfs.cpio.gz`. Generate the latter two in a fresh build directory from the repository root:

```sh
mkdir -p build
bash tools/make-initramfs.sh /path/to/static-arm-busybox build/phj00-maint-initramfs.cpio.gz
mkimage -A arm -O linux -T script -C none -n PHJ00 -d boot/boot.cmd build/boot.scr
```

Use a trusted, static ARM BusyBox with ash, sleep, mount, cat, mkdir and switch_root. Changing the partition start or device numbering requires adapting [init](../../boot/init). A first attempt using one ext3 partition stopped at VFS error -30. The layout above is the one that reached Debian.

## Experimental BT2 profile

Use the build environment above with LINUX_TREE set. This profile uses the [snd-rane-sl3](https://github.com/nvgeele/snd-rane-sl3) revision pinned in config/sources.tsv. The script patches a copy of the driver. This kernel's ALSA API requires explicit allocation and release of the vmalloc buffer. The patch also waits for USB transfers to finish before releasing memory.

```sh
git clone https://github.com/nvgeele/snd-rane-sl3.git
export SL3_TREE="$PWD/snd-rane-sl3"
bash tools/build-kernel.sh bt2
```

The profile keeps Broadcom UART, adds LZO zram and builds snd-usb-audio and snd-rane-sl3 as separate modules. The latter declares USB ID 1cc5:0001. Zram swap needs configuration after booting BT2.

The optional [bt02.cmd](../../boot/bt02.cmd) assumes our experimental eMMC installation and its /internal.gz. A RAM-loaded bootloader can select it to load /bt2/zImage and /bt2/phj00-bt.dtb. It masks bluetooth.service and blocks alias loading of hci_uart for that boot. Keep boot.scr intact. The cause of the reported freeze after power on remains unknown.

### First BT2 boot

The temporary APX selector booted a kernel with the -phj00-bt2 suffix. Wi-Fi SSH, battery and rotation services returned with no failed units. Bluetooth stayed inactive. snd_rane_sl3 loaded before attaching the device. A 512 KiB write to an empty zram device matched on readback before reset. We activated 512 MiB of LZO swap at priority 100 for this boot only. Swap priority is separate from vm.swappiness, which remained at 60.

The SL3 appeared on USB 2-1 at 480 Mb/s. ALSA retained Ventana and added RaneSL3. With outputs muted, an ordinary user played silence for 2 and 10 seconds. The driver completed 12,012 URBs each way with zero discontinuities, underruns or overruns. Input transfers provide clock feedback and do not verify audio capture.

```sh
aplay -D hw:RaneSL3,0 -t raw -f S24_3LE -c 6 -r 48000 --period-size=1024 --buffer-size=4096 -d 10 /dev/zero
cat /proc/asound/RaneSL3/statistics
```

## Surco on eMMC and N-Trig test

The development tablet selects BT2 with a verified copy of bt02.scr at /boot/boot.scr. The previous selector is at /boot/boot-pre-bt2.scr alongside its original binaries. The kernel retains its version suffix for module lookup. Bluetooth remains blocked. After testing tc01.scr over APX, we copied it to /boot/boot.scr and retained BT2 at /boot/boot-pre-touch.scr.

The [board source](https://github.com/Koshu/thinkpad_tablet_jb_kernel/blob/271082d9581abcedf2ccbb0981ab8f375c457376/arch/arm/mach-tegra/board-ventana.c#L644-L675) assigns SPI1, CS0, mode 0, 3 MHz, PA5, PQ7 and PV6 to N-Trig. We built drivers/ntrig as an external module against the exact BT2 build. All 35 symbols resolved in the power control build. The experimental reader uses the original driver's provisional 9600 × 7200 limits. Validate contacts, corners and rotation before enabling it by default.

Ventana's conf_ate set SPID and SPIE back to high impedance. Reads returned zeros even as the SPI counter advanced. Surco keeps SPID and SPIE as outputs and SPIF as input. The panel returned the A5 5A E7 7E signature and 100-byte frames with six contact slots. During a drag the first contact byte was 07 and byte 11 stayed at 01. The driver checks the tip bit to identify active contacts.

Install extra/surco_touch.ko under the BT2 module directory. After depmod, /etc/modules-load.d/surco-touch.conf loads surco_touch. The surco-panel service restores the state at startup. Rebinding took about three seconds in X. Keeping the node registered reduced the power-on write to 528 ms plus 50 ms before polling. Actual touch readiness depends on the sensor.
