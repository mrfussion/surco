# Surco — Reading the eMMC backup

[Home](../../README.md) · [Español](../es/backup.md)

Our tablet exposed the removable SD as mmcblk1 and a 32 GB MBG8FA as mmcblk2. Those names can change. Check type, capacity and mounts on your own device. The running Debian system was on the SD. We kept internal storage unmounted during acquisition.

## What the files mean

| Area | Format on the Mac |
| --- | --- |
| User area, 62,521,344 sectors of 512 bytes | 954 gzip files of 32 MiB uncompressed each, numbered by MiB offset from 00000 to 30496 |
| boot0 and boot1 | Two separate gzip files of 512 KiB uncompressed each |
| Integrity | SHA256-uncompressed.txt contains a SHA-256 digest and the filename without .gz on each line |

The private capture tool streamed blocks over the USB serial console and compared their checksums on both ends. It reread each compressed file before committing it to the manifest. Interrupted reads were retried. The capture tool is tied to the test device and is excluded from this repository.

Run the verifier on a local directory outside the checkout. It reads the manifest once and only checks entries in that snapshot.

```sh
python3 tools/verify_backup.py /path/to/PHJ00-backup
```

Exit 0 means all 956 expected files matched. Exit 2 with a verified count means partial coverage. Exit 1 reports a read or verification failure. The final digest covers the uncompressed user area in offset order. Keep the two boot areas separate. Store a trusted copy of the manifest independently.

## Can we read Android?

Yes. On this particular tablet a 500 MiB filesystem began at byte 28,311,552. Reassembling that range from the verified chunks and reading it with debugfs yielded Android 4.0.3, 125 APKs and the radio calibration. That range contains system files. User data requires separate identification. Avoid assuming this offset applies to other devices.

A verified copy does not establish that a restore will boot. RPMB, hardware fuses and device keys are outside this format. Preserve the original tablet until recovery has been tested. Never publish raw backups, personal data or firmware extracted from a device.
