#!/bin/sh
# Debian 12 armhf, Tegra 2. Run inside a clean checkout of
# https://github.com/djcmd-project/djcmd at 0f8830a2d886450e81e07cd7b957d6ebe4a4856f
# Dependencies: gcc libc6-dev libasound2-dev libncurses-dev libsqlite3-dev
set -eu
build=$(mktemp -d)
trap 'rm -f "$build"/*.o; rmdir "$build"' EXIT
for src in djcmd.c djcmd_audio.c djcmd_fx.c djcmd_help.c djcmd_usb.c djcmd_ui.c djcmd_midi.c djcmd_library.c audiofile.c; do
    gcc -O2 -fno-trapping-math -mcpu=cortex-a9 -mfpu=vfpv3-d16 -mfloat-abi=hard -c "$src" -o "$build/${src%.c}.o"
done
gcc -o djcmd "$build"/*.o -lasound -lpthread -lm -lncursesw -lsqlite3 -latomic
