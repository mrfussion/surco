# Surco — Debian on the Lenovo ThinkPad Tablet

**English** · [Español](README.es.md)

Surco brings Debian 12 armhf to the original ThinkPad Tablet (PHJ00, Tegra 2, 1 GiB). It boots to a console from eMMC. Run `startx` as a regular user to open Openbox.

The test system uses BT2. The SD and APX instructions cover development and recovery. The internal installation replaced Android. There is no installable release yet.


| Component | What we observed |
| --- | --- |
| Display and input | LCD console and keyboard case work. Touch tested with ScummVM. Pen untested. |
| USB | A real Debian login on ttyGS0, with Bash and job control. |
| Storage | Root and /boot mounted by label after installing udev. All 956 backup files passed SHA-256 verification. |
| Wi-Fi | BCM4329 works with the tablet’s own calibration. IPv6 and DHCPv4 tested in one session. |
| Bluetooth | Disabled in BT2 after a lockup. |
| Rane SL3 | Six-channel silent playback verified at 48 kHz. |

## Surco command

Run `surco` for help and examples or `surco status` for a summary. Each section prints its status first, followed by available actions. Append `show` to get just the first line. Queries work as a regular user. Changes may prompt for sudo. The physical button and CLI share the persistent touch setting. Rotation returns to automatic on reboot.

| Command | Action |
| --- | --- |
| `surco panel up` / `surco panel down` | Draw at the top or bottom right |
| `surco bat` | Battery and capacity |
| `surco bat percent` | A number from 0 to 100. Missing or stale data returns a failure and no standard output. |
| `surco touch [show\|on\|off\|toggle]` | Read or change touchscreen state |
| `surco rotary [show\|lock\|unlock\|toggle]` | Read or lock the current angle |
| `surco wifi menu` | Nearby Wi-Fi and profiles |
| `surco bt menu` | Bluetooth status on BT2 |
| `surco usb show` | Inspect the console and host devices |
| `surco usb tty` | Start the serial login if inactive |
| `surco x start` | Start Openbox |
| `surco x scummvm` | Start only ScummVM from a local console |

The ANSI panel draws once and restores the cursor. It reserves no space and runs no background updater. It can overwrite corner text and scrolls with the console. `surco panel show` prints one plain line. WIFI indicates link state and BT indicates controller presence.

BT2 fixes the console port in peripheral mode. `surco usb host` reports the limitation and returns 3 without changing the connection. The folio already provides USB host.

## Start here

1. [Hardware, recovery and boot procedure](docs/en/boot.md)
2. [Source revisions, builds and SD layout](docs/en/build.md)
3. [Wi-Fi, Bluetooth and troubleshooting](docs/en/hardware.md)
4. [Backup format and verification](docs/en/backup.md)
5. [Milestones and next tests](docs/en/roadmap.md)
6. [Consoles, DJ tools, graphics and USB](docs/en/plan.md)

The kernel is a board-specific 2019 development snapshot. A newer generic Debian kernel has not been tested here. Keep this experimental system off untrusted networks. The published SD init stops on a failed check. This variant without a rescue shell still needs hardware testing.

Run `make check` with Bash, Make and Python 3.9+ for offline checks. See [contributing](CONTRIBUTING.md) and [source credits and licensing](NOTICE.md) before sharing changes.

## Optional graphical session

[Shared ScummVM, NetSurf, audio and djcmd](docs/en/media.md)

[Openbox with startx from a regular account](docs/en/x11.md)

## License

[GPL-2.0-or-later](LICENSE) · [NOTICE.md](NOTICE.md)
