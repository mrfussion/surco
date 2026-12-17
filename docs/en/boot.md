# Surco — From APX to a Debian login

[Home](../../README.md) · [Español](../es/boot.md) · [Build notes](build.md)

This is the sequence tested with a prepared SD and a working PHJ00 BCT. Verify the board first. ThinkPad Tablet 2 and other Lenovo models need different boot files. The [backup](backup.md) is independent of booting the SD.

## Before applying power

- Use a charged tablet, a data cable, a keyboard case and an SD with the [two-partition layout](build.md). Keep known-good boot files on the Mac.
- Obtain a BCT verified for your own board. It configures memory before U-Boot starts. The reference repository’s BCT differed from our working file. Substituting one based on the product name alone is untested.
- Boot the tablet in APX using the recovery sequence for your revision. We verified the connection with the commands below. We have not documented a repeatable button sequence yet.

## Load U-Boot into RAM

On macOS, set the three paths to your local files. Confirm that exactly one target appears as APX. The tested Tegra 2 USB product ID was 0x7820.

```sh
ioreg -p IOUSB | grep APX
TEGRARCM=./tegrarcm
BCT=./thinkpad-phj00.bct
UBOOT=./u-boot-phj00.bin
"$TEGRARCM" --bct="$BCT" --bootloader="$UBOOT" --loadaddr=0x108000 --usb-timeout=5000
```

The load address is for the combined Tegra image, including SPL. A successful transfer only confirms delivery. Wait for the LCD or the USB serial device to verify Linux. If the miniloader succeeds but platform information fails, check APX enumeration before retrying. Do not use flash commands.

## SD startup

The [init script](../../boot/init) waits six seconds, checks the SD type and partition offset, mounts root read-only and hands PID 1 to systemd. A failed check stops boot. Power off and inspect the SD on a separate machine. This variant still needs hardware testing.

Open a single serial session in iTerm2. Substitute the actual device from the listing.

```sh
ls /dev/cu.usbmodem*
screen /dev/cu.usbmodemXXXX 115200
```

Use the account configured when building your SD. Set a private password locally. In Debian, check the following.

```sh
tty
findmnt -no SOURCE /
findmnt -no SOURCE /boot
systemctl is-system-running
systemctl --failed --no-pager
```

On the test unit the results were ttyGS0, mmcblk1p2, mmcblk1p1 and eventually running, with zero failed units. An early starting state can reflect random-seed initialization. Inspect `systemctl list-jobs` before assuming a hang.

## Recovery

If characters disappear, check for another shell or getty reading ttyGS0. Stop the duplicate reader before trying again. Never mix an interactive session with raw backup transfer. For a clean shutdown use `systemctl poweroff` in Debian and wait for the tablet to power down before removing the SD.

## Compact U-Boot tested over APX

This unit has a 524,288-byte boot0 area. The original 555,008-byte image exceeds that capacity. Disabling EFI_LOADER and CMD_BOOTEFI and regenerating the configuration with olddefconfig produced a 489,996-byte u-boot-tegra.bin. Packaging it with the tablet's own BCT using cbootimage for Tegra 20 produced a 506,880-byte image. We verified the entire binary at offset 16,384.

For the RAM test, use u-boot-tegra.bin with the separate BCT and the rescue SD. Check Debian startup and the USB console. Before writing to eMMC, review the second BCT entry, which still points to the original loader at block 384. An APX test validates only the USB loading path.

The compact binary booted Debian 12 from SD. We confirmed ttyGS0, systemd in the running state, zero failed units and Wi-Fi DHCPv4.

## Experimental internal installation

On our MBG8FA with 62,521,344 sectors of 512 bytes, we replaced Android user data. The new MBR has a bootable 128 MiB ext2 PHJ00EMBOOT partition starting at sector 4,892,672 and a 27.3 GiB ext4 PHJ00EMROOT partition starting at sector 5,154,816. These offsets are device-specific. The SD retains its own labels. Avoid booting Android after this change because it could reinitialize the data area.

The board device tree assigns mmc0 to eMMC in U-Boot. Linux uses mmcblk2. The internal initramfs checks MMC type, model and starting sector before mounting root. Standalone power-on remains untested.

## Console login

With linuxlogo installed, run `sh config/console/make-issue.sh` and inspect the output before using it as /etc/issue. Save the previous file first. The banner uses fixed details for this PHJ00 and agetty fills in the kernel and terminal. Apply with `agetty --reload`.

Install config/console/phj-login.service in /etc/systemd/system and run `systemctl enable --now phj-login.service`. Before login it disables ignore_loglevel and limits all consoles to critical or more severe messages. The full kernel log remains available through `dmesg`.
