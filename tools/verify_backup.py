"""Read an existing PHJ00 backup. Never open raw devices or write images."""
import argparse
import gzip
import hashlib
from pathlib import Path
import re
import sys

MIB = 1024**2


def layout():
    for index in range(2):
        yield f"mmcblk2boot{index}.img", MIB // 2
    for offset in range(0, 30528, 32):
        yield f"mmcblk2-{offset:05d}MiB.img", 32 * MIB


def verify(folder, expected):
    manifest = folder / "SHA256-uncompressed.txt"
    hashes = {}
    for line in manifest.read_text(encoding="ascii").splitlines():
        digest, name = line.split()
        if (name not in expected or name in hashes
                or not re.fullmatch("[0-9a-f]{64}", digest)):
            raise ValueError(f"Unexpected manifest entry: {name!r}")
        hashes[name] = digest
    combined = hashlib.sha256()
    checked = 0
    for name, size in expected.items():
        if name not in hashes:
            continue
        path = folder / (name + ".gz")
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing or unsafe file: {name}")
        digest = hashlib.sha256()
        length = 0
        with gzip.open(path, "rb") as stream:
            for chunk in iter(lambda: stream.read(MIB), b""):
                length += len(chunk)
                if length > size:
                    raise ValueError(f"Oversize: {name}")
                digest.update(chunk)
                if name.startswith("mmcblk2-"):
                    combined.update(chunk)
        if length != size or digest.hexdigest() != hashes[name]:
            raise ValueError(f"Length or SHA-256 mismatch: {name}")
        checked += length
    print(f"Verified {len(hashes)}/{len(expected)} files, {checked} bytes")
    if len(hashes) != len(expected):
        return 2
    print("mmcblk2 SHA-256", combined.hexdigest())
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    try:
        sys.exit(verify(parser.parse_args().folder, dict(layout())))
    except (ValueError, OSError, EOFError) as error:
        sys.exit(str(error))
