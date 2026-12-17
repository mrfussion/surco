# Surco — Milestones and next tests

[Home](../../README.md) · [Español](../es/roadmap.md)

Surco is shared as experimental source code ahead of version 1.0. There is no installable image yet.

## 2026-12-15 · First SD boot

- [x] Load U-Boot from a Mac over APX and reach the LCD console.
- [x] Enter Debian without a manual switch_root and confirm both SD mounts. Systemd reached running with zero failed units.
- [x] Recover Android system files and use the original calibration for Wi-Fi. Transfer 8 MiB over IPv6 and renew a DHCPv4 lease.
- [x] Build the BT1 kernel and check module versions. The tablet booted with hci0 powered on.

## Status on 2026-12-17

The test tablet runs Debian from eMMC with BT2. Standalone power-on still needs verification. Touch worked with ScummVM and six-channel silent playback worked with the Rane SL3. Bluetooth remains disabled after a lockup.

## Before distributing an installable image

1. Keep a second backup and verify read-only reconstruction.
2. Rebuild on clean Linux and test SD startup without the rescue shell on another PHJ00.
3. Document APX buttons, standalone startup and recovery.
4. Test Wi-Fi across two reboots, pen, suspend and battery. Investigate the Bluetooth lockup.
5. Review binary redistribution licenses and separate device-specific files.

For every update record the date, revision, hardware, test, result and rollback path. Update both language versions and the status table together.

[Usage plan and test criteria](plan.md)
