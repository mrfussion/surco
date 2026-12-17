setenv kernel_addr_r 0x01000000
setenv ramdisk_addr_r 0x02000000
setenv fdt_addr_r 0x03000000
setenv bootargs console=ttyGS0,115200n8 console=ttyS0,115200n8 console=tty0 loglevel=8 ignore_loglevel
ext2load mmc ${devnum}:${distro_bootpart} ${kernel_addr_r} /zImage
ext2load mmc ${devnum}:${distro_bootpart} ${ramdisk_addr_r} /phj00-maint-initramfs.cpio.gz
setenv initrd_size ${filesize}
ext2load mmc ${devnum}:${distro_bootpart} ${fdt_addr_r} /tegra20-ventana.dtb
bootz ${kernel_addr_r} ${ramdisk_addr_r}:${initrd_size} ${fdt_addr_r}
