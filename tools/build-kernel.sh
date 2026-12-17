#!/usr/bin/env bash
# Work in a fresh Linux scratch directory. Never install to the host.
set -euo pipefail
repo=$(cd "$(dirname "$0")/.." && pwd)
profile=${1:-baseline}
case "$profile" in baseline|bt1|bt2) ;; *) echo 'Use baseline, bt1 or bt2' >&2; exit 2;; esac
: "${LINUX_TREE:?Set LINUX_TREE to a checkout of dpavlin/linux}"
rev=$(awk '$1=="linux"{print $2}' "$repo/config/sources.tsv")
git -C "$LINUX_TREE" cat-file -e "$rev^{commit}"
if [[ $profile == bt2 ]]; then
  : "${SL3_TREE:?Set SL3_TREE to a checkout of nvgeele/snd-rane-sl3}"
  sl3_rev=$(awk '$1=="sl3"{print $2}' "$repo/config/sources.tsv")
  SL3_TREE=$(cd "$SL3_TREE" && pwd)
  git -C "$SL3_TREE" cat-file -e "$sl3_rev^{commit}"
fi
work=$(mktemp -d "${TMPDIR:-/tmp}/phj00.XXXXXXXX")
echo "Build directory: $work"
mkdir "$work"/{src,obj,stage}
git -C "$LINUX_TREE" archive "$rev" | tar xf - -C "$work/src"
cd "$work/src"
git apply --check "$repo/patches/linux.patch"
git apply "$repo/patches/linux.patch"
cp "$repo/config/$profile.config" "$work/obj/.config"
export ARCH=arm CROSS_COMPILE=arm-linux-gnueabihf- LOCALVERSION=
build() { make O="$work/obj" HOSTCFLAGS=-fcommon -j"${JOBS:-4}" "$@"; }
build olddefconfig
targets=(zImage modules tegra20-ventana.dtb)
if [[ $profile != baseline ]]; then
  cp "$repo/boot/phj00-bt.dts" arch/arm/boot/dts/
  targets+=(phj00-bt.dtb)
fi
build "${targets[@]}"
build INSTALL_MOD_PATH="$work/stage" INSTALL_MOD_STRIP=1 modules_install
k=$(cat "$work/obj/include/config/kernel.release")
if [[ $profile == bt2 ]]; then
  mkdir "$work/sl3"
  git -C "$SL3_TREE" archive "$sl3_rev" | tar xf - -C "$work/sl3"
  (cd "$work/sl3" && git apply "$repo/patches/sl3-linux5.patch")
  module="$work/sl3/snd-rane-sl3"
  build M="$module" modules
  install -Dm644 "$module/snd-rane-sl3.ko" "$work/stage/lib/modules/$k/extra/snd-rane-sl3.ko"
fi
depmod -b "$work/stage" "$k"
if [[ $profile == bt2 ]]; then
  for m in snd_rane_sl3 zram snd_usb_audio; do
    modinfo -b "$work/stage" -k "$k" "$m"
  done
fi
if [[ $profile != baseline ]]; then
  modinfo -b "$work/stage" -k "$k" hci_uart
fi
echo "Kernel and DTBs: $work/obj/arch/arm/boot"
echo "Modules: $work/stage/lib/modules/$k"
