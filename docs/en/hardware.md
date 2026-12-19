# Surco — Hardware field notes

[Home](../../README.md) · [Español](../es/hardware.md)

## Wi-Fi · Broadcom BCM4329

The SDIO identifier was `02d0:4329`. Debian supplied the binary firmware. The stock Android system partition held the board calibration in `/etc/nvram_4329.txt` relative to that partition. We verified the file after transfer and placed it at `/lib/firmware/brcm/brcmfmac4329-sdio.txt` on the Debian SD. Use your own board’s data. The repository excludes calibration, radio addresses and vendor binaries.

After reloading brcmfmac, wlan0 appeared. The driver still logged some unsupported operations. A real association, IPv6 transfer and IPv4 lease renewal verified connectivity beyond scanning. After the in-memory test, we saved the network settings on the SD with mode 0600 and enabled both services. Reboot testing remains pending.

| Symptom | What helped |
| --- | --- |
| Wi-Fi module missing | Compare `uname -r`, `ls /lib/modules` and `modinfo brcmfmac`. Install matching modules before running depmod. |
| Firmware loads but no wlan0 | Check the requested calibration filename in `dmesg`. The binary alone was insufficient here. |
| Associated but no IPv4 | Check `wpa_cli -i wlan0 status`, `ip -br addr` and `networkctl list`. Networkd reported unmanaged. BusyBox udhcpc with a lease hook worked. |
| Emergency prompt waiting for PHJ00BOOT | Verify both labels with blkid. Installing udev and running its device discovery restored the label links. D-Bus was also needed by wpa_supplicant. |

## Bluetooth · BT1 experiment

Stock Android started brcm_patchram_plus on ttyHS2. The original kernel associated Bluetooth shutdown, device wake and host wake with GPIOs 160, 161 and 166. [The test tree](../../boot/phj00-bt.dts) maps those to PU0, PU1 and PU6 and selects UARTC. The mapping and active-high polarities still need hardware confirmation.

BT1 enables serdev, H4 and the Broadcom UART driver. This kernel uses the BCM4330 compatible string to select the common driver. The second string is a fallback and does not establish the chip revision. Initial speed is limited to 115200. Android used up to 3000000. Linux maps subversion 0x4217 to BCM4329B1.hcd. Check the requested filename before using your own Android bcm4329.hcd.

On a separate SD boot with the test DTB and matching modules, check `modinfo hci_uart`, `dmesg | grep -Ei 'bluetooth|brcm|bcm|uart'` and `bluetoothctl list` after installing BlueZ. Test pairing, Wi-Fi coexistence and USB login before promoting this build.

We installed BlueZ 5.66, the BT1 modules and firmware on the SD. SHA-256 checks confirmed the test files and the unchanged original script. The alternate RAM loader looks for `bt01.scr`, which selects `zImage-bt1` and `phj00-bt.dtb`. To return to the previous boot path, load the original U-Boot over APX. BT1 booted on the tablet. Linux detected BCM4329B1 and loaded build 0522. BlueZ reported hci0 powered on. Pairing remains pending.


## SD console and network setup

We enabled `getty@tty1`, `getty@tty2` and `getty@tty3` alongside `serial-getty@ttyGS0`. All three local services were active and enabled. Keyboard case switching requires a separate test. The default target is `multi-user.target`.

The [phj-dhcp unit](../../config/network/phj-dhcp.service) requires `wpa_supplicant@wlan0`, ARM BusyBox with udhcpc and an executable [lease hook](../../config/network/lease) under /usr/local/lib/phj. The private file /etc/wpa_supplicant/wpa_supplicant-wlan0.conf uses root:netdev with mode 0640. Keep it out of Git. Check your subnet if the client omits the prefix, since the hook falls back to /24. On each lease or renewal, the hook writes the DHCPv4 DNS servers to /etc/resolv.conf without fixed fallback servers. Deconfiguration clears the entries. This requires a regular resolv.conf without a competing resolver manager. Avoid running two DHCP clients at the same time.

## Lenovo Keyboard Folio

USB device 1241:0003 exposes keyboard and consumer control interfaces. The [config/folio](../../config/folio) rules select both by stable symlinks. Packages include triggerhappy, alsa-utils, playerctl, libpam-systemd and dbus-user-session. We masked triggerhappy.service and triggerhappy.socket to prevent duplicate actions. Each phj-folio instance runs without Xorg and executes rules as root. Keep the files root-owned and writable only by root.

Edit /etc/phj00/keys.conf (1 for press, 2 for repeat) and run `systemctl restart 'phj-folio@*.service'`. The /usr/local/lib/phj/folio helper adjusts Ventana Digital Playback Volume in 2.25 dB steps capped at 0 dB. Mute saves the level in /run and restores it on the second press. One physical volume-down press changed both channels from 96 to 93. Previous, play/pause and next require an active local session with an MPRIS player. Playback testing is pending.

The built-in volume buttons use `gpio-keys` and share the audio helper with the folio. A separate instance handles only volume to preserve tablet shortcuts. Run these commands as root from the repository root and reboot the tablet.

```sh
install -m 0644 config/folio/volume.conf /etc/phj00/
install -m 0644 config/folio/phj-volume@.service /etc/systemd/system/
install -m 0644 config/folio/92-phj-volume.rules /etc/udev/rules.d/
```

On text consoles phj-vt.service loads /etc/phj00/console.map for Ctrl+Alt+1, 2 and 3 to select tty1, tty2 and tty3. KEY_HOMEPAGE returns to tty1. KEY_ZOOMOUT and KEY_ZOOMIN adjust brightness from 1 to 7 through /usr/local/lib/phj/brightness. KEY_BRIGHTNESS_CYCLE cycles through those levels if emitted. The panel was tested from 6 to 5 and back to 6. Physical legends still need verification.

The folio Ctrl/Menu key emitted KEY_MENU (c0040). The 91-phj-ctrl.rules rule maps it to left Ctrl only on that Lenovo interface. With Ctrl recognized, Ctrl+Alt+Left/Right needed explicit bindings in console.map. Alt+Left/Right still cycles consoles and Ctrl+Alt+1/2/3 selects one directly. The loadkeys maps apply in text mode.

## PHJ00 battery and rotation

Run `bateria` for the charge percentage and full/design capacity ratio. Every 30 seconds phj-battery reads the original controller using SMBus without sending charging commands. Address 0x58 on i2c-1 mux channel 1 corresponds to /dev/i2c-5 on the tested kernel. Word reads use 0 (percentage), 3 (signed current), 7 (full capacity) and 8 (design capacity). Negative current coincided with discharge from 58 to 57%. Charging still needs testing. The service sends wall notices at 15 and 7% during discharge. It does not shut down the tablet or provide a UPower battery.

phj-rotate uses kxcjk-1013 for the KXTF9 and event 153 on gpio-keys. In the folio the X axis measured around +450 counts. Flat and diagonal positions are ignored. The button toggles between holding the current angle and following the sensor. Run `rotacion` to check status or `rotacion alternar` with sudo access to toggle. The lock resets at boot. fbcon rotates text consoles and phj-xrotate applies RandR as the Openbox user. Testing confirmed the physical rotation lock and console switching between portrait and landscape. Dock orientation, X session rotation and touch mapping still need validation.

From [config/tablet](../../config/tablet), install both .py files under /usr/local/lib/phj, units under /etc/systemd/system and phj-accel.conf under /etc/modules-load.d. Install bateria, rotacion and phj-xrotate as executables under /usr/local/bin. Run `systemctl daemon-reload`, `modprobe kxcjk-1013` and `systemctl enable --now phj-battery phj-rotate`. Requires Python 3, xrandr and the same board and bus topology.

## Bash panel and login

Install config/tablet/prompt.bash at /usr/local/lib/surco/prompt.bash and append this line to /etc/skel/.bashrc for new Bash accounts. For existing accounts, use the user's ~/.bashrc.

```bash
[[ ! -r /usr/local/lib/surco/prompt.bash ]] || . /usr/local/lib/surco/prompt.bash
```

The panel draws before each local Bash prompt with TERM=linux and at least 54 columns. It preserves PS1, uses Bash builtins and shows the latest published reading. Set `SURCO_PANEL=down`, `SURCO_PANEL=off` or `SURCO_PANEL=up` in the session. Drawing occupies 53 cells and can overwrite text. It does not refresh while other programs run.

Keep the Debian logo in /etc/issue with the title “Surco  |  Lenovo ThinkPad Tablet” and the line `Consola \l`. Install config/console/10-uname over the matching welcome generator in /etc/update-motd.d. The kernel suffix remains available to uname and module lookup.

In /etc/skel/.bashrc include `linux` in the Debian color prompt case so local consoles inherit the green and blue prompt. Keep backups outside /etc/skel.

## Connection menus

At a local Bash prompt the button next to touch opens `surco wifi menu` (158, KEY_BACK). The next opens `surco bt menu` (172, KEY_HOMEPAGE). Press Esc to return. The mapping uses config/folio/console.map and config/tablet/prompt.bash. It needs no background handler and does not open menus over X.

Install config/network/surco-radio at /usr/local/lib/surco/surco-radio with mode 0755. Install config/network/dialogrc as /etc/surco/dialogrc with mode 0644 for a black background scoped to these menus. The screen clears on exit. It uses dialog and the wpa_supplicant socket with `ctrl_interface=DIR=/run/wpa_supplicant GROUP=netdev`. The configuration file is shared as root:netdev with mode 0640. Only add trusted accounts to netdev. Members can read credentials and control Wi-Fi. Run `sudo adduser USER netdev` and start a fresh login session. Bluetooth uses the separate bluetooth group.

New WPA2 personal profiles are temporary. Selecting a network disables the others until a different profile is selected or wpa_supplicant restarts. Failed association triggers an attempt to restore the previous selection. Check DHCP when switching subnets. The menu does not restart the DHCP client. BT2 keeps Bluetooth blocked and displays a notice. Managing already paired devices requires an operational controller and remains untested.
