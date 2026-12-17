# Surco — Usage profile

[Home](../../README.md) · [Español](../es/plan.md) · [Milestones](roadmap.md)

Open backlog for version 1.0. The proposed order preserves access while drivers change. Check items only after testing them on the tablet.

## 1. Consoles and access

- [ ] Boot into `multi-user.target`. Keep independent local logins on tty1, tty2 and tty3. USB ttyGS0 is additional. Leave a process running in each session and check it after switching back.
- [ ] Measure keyboard case events with `showkey` or `evtest`. Test Alt+F1/F2/F3 in text mode and Ctrl+Alt+F1/F2/F3 from X. If function keys are missing, choose alternatives after measuring the events. Reserve another VT for X.
- [ ] Install and validate `less`, `vim`, `kbd`, `evtest`, `alsa-utils` (alsamixer, aplay and arecord), `openssh-client` and `openssh-server`. Leave the SSH server off until public-key access is requested. Change the lab password before exposing SSH.
- [ ] Test `wpa_cli`, `iw`, `rfkill` and `bluetoothctl` from the console. Keep private Wi-Fi configuration outside Git. Verify DHCP, DNS and reconnection across two boots. The SD now has udhcpc enabled. Avoid running two DHCP clients at once.

## 2. Input and Bluetooth

- [x] BT1 booted from SD. Linux identified BCM4329B1, loaded build 0522 and BlueZ reported hci0 powered on.
- [ ] Confirm discovery, authorized pairing, reconnection and simultaneous Wi-Fi use. The first discovery result remains unconfirmed.
- [ ] Enumerate touch, pen and physical button events. Test all four screen corners and rotation in X. Record short and long presses and defer assigning functions until chosen.

## 3. Audio and DJ tools

- [x] BT2 cross-build verified for ARMv7. All 65 required SL3 symbols resolved.
- [x] Physical SL3 detected and six-channel silent playback verified at 48 kHz.
- [ ] Test capture, analog output and hot unplug.
- [ ] Check lsusb, aplay -l and arecord -l. Measure channels, latency and dropouts during simultaneous recording and playback on real hardware.
- [ ] Build [DJCMD](https://github.com/djcmd-project/djcmd) for armhf. Test playback, cueing and controls in a text console without X.
- [ ] Run [xwax](https://xwax.org/) under X with the interface, control signal and audio output. Log resource usage and dropouts before tuning buffers.

## 4. On-demand graphics

- [ ] Test Xorg, xinit and Openbox as a regular user. Put `exec openbox-session` in that user's .xinitrc. Launch with `startx` without an automatic display manager. Exit Openbox back to text mode.
- [ ] Compare NetSurf, Falkon and Midori subject to armhf availability. Try NetSurf first and measure memory usage, stability and compatibility with the required sites. Availability of all three is unconfirmed.
- [ ] Check free space and simulate installs with `apt-get -s`. If the 2 GB SD is too small, test a larger SD before touching eMMC.

## 5. USB and recovery

- [ ] Map ports separately. The keyboard case already used a host controller. The console port is fixed to peripheral in the DTB.
- [ ] Aim for host mode by default where electrically supported. Verify OTG, VBUS power and driver support before connecting two hosts. Preserve APX and a known recovery path.
- [ ] Consider a shell role selector only if the controller supports switching. Otherwise test two boot profiles with a reboot. Verify SSH and a local TTY first. Avoid switching from the only connection that would be lost.
