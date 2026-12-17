#!/usr/bin/env bash
# Linux host with GNU cpio. Input is a trusted static ARM BusyBox executable.
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
src=${1:?Supply a static ARM BusyBox}
out=${2:?Supply a new .cpio.gz file}
file "$src" | grep -Eq 'ELF 32-bit.*ARM.*statically linked'
d=$(mktemp -d)
trap 'rm -rf -- "$d"' EXIT
mkdir "$d"/{bin,dev,proc,sys,tmp,etc}
install -m755 "$src" "$d/bin/busybox"
install -m755 "$repo/boot/init" "$d/init"
for name in sh mount cat mkdir switch_root; do ln -s busybox "$d/bin/$name"; done
set -C
(cd "$d"; find . -print0 | cpio --null --quiet -o -H newc -R 0:0) | gzip -n > "$out"
gzip -t "$out"
