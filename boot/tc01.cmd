setenv kernel_addr_r 0x01000000
setenv ramdisk_addr_r 0x02000000
setenv fdt_addr_r 0x03000000
setenv bootargs console=ttyGS0,115200n8 console=ttyS0,115200n8 console=tty0 loglevel=8 ignore_loglevel systemd.mask=bluetooth.service modprobe.blacklist=hci_uart
if ext2load mmc ${devnum}:${distro_bootpart} ${kernel_addr_r} /bt2/zImage; then
 if ext2load mmc ${devnum}:${distro_bootpart} ${ramdisk_addr_r} /internal.gz; then
  setenv initrd_size ${filesize}
  if ext2load mmc ${devnum}:${distro_bootpart} ${fdt_addr_r} /bt2/surco-touch.dtb; then
   bootz ${kernel_addr_r} ${ramdisk_addr_r}:${initrd_size} ${fdt_addr_r}
  fi
 fi
fi
