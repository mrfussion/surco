#!/bin/sh
set -eu
printf '\033[0m\033[2J\033[H'
linux_logo -i -L debian_banner_2 -l -w 80 | sed 's/\\/\\\\/g'
printf '\033[0m\033[1;37m    Lenovo ThinkPad Tablet  |  PHJ00\033[0m\n'
printf '    NVIDIA Tegra 2  |  2 x Cortex-A9  |  1 GiB RAM  |  32 GB eMMC\n'
printf '    Debian GNU/Linux 12 (bookworm)  |  armhf  |  1280 x 800\n'
printf '    Kernel %s  |  %s\n\n' '\r' '\l'
