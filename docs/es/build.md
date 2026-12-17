# Surco — Compilación y esquema de la SD

[Inicio](../../README.es.md) · [English](../en/build.md) · [Arranque](boot.md)

Estas notas describen la configuración que funcionó. Los scripts reúnen pasos de varias compilaciones manuales. Queda repetir el proceso completo desde cero y probarlo en otra placa.

## Fijar las versiones

[El registro de fuentes](../../config/sources.tsv) identifica las revisiones exactas. Guardá el código de Linux en un sistema de archivos que distinga mayúsculas, por ejemplo un volumen Linux de Docker. Algunas rutas del kernel solo difieren en las mayúsculas. En la Mac esas colisiones pueden aparecer como cambios en el código.

- Aplicá [el parche para macOS](../../patches/tegrarcm-macos.patch) a NVIDIA tegrarcm en la revisión indicada. Agrega la función de errores que falta. Seguí las instrucciones de compilación de esa revisión.
- [El parche de U-Boot](../../patches/u-boot.patch) reúne los ajustes locales para la variante Tegra. Compilamos para Ventana. Cargamos la imagen combinada `u-boot-tegra.bin` con el nombre `u-boot-phj00.bin`. Conservá el SPL correspondiente y verificá el BCT de la placa por separado.
- [El parche de Linux](../../patches/linux.patch) adelanta una opción del compilador ARM y configura el controlador USB como periférico. El script lo aplica en una carpeta temporal.

## Kernel y módulos

Usamos Ubuntu 22.04 con GCC 11 para ARM de coma flotante por hardware. En Linux, desde la raíz del proyecto:

```sh
apt-get install git make build-essential gcc-arm-linux-gnueabihf bc bison flex libelf-dev libssl-dev kmod cpio file u-boot-tools
export LINUX_TREE=/ruta/a/dpavlin-linux
bash tools/build-kernel.sh baseline
```

El repositorio local debe contener la revisión indicada. El script compila desde una copia creada por Git y conserva el original. Para el [experimento Bluetooth](hardware.md), usá `bt1` en lugar de `baseline`. Genera además `phj00-bt.dtb`. Guardá juntos el kernel y el DTB que ya arrancaron. El directorio de módulos debe coincidir exactamente con `uname -r`. Una diferencia en el sufijo impidió cargar el primer módulo de Wi-Fi.

## SD de la prueba

La tabla DOS usa sectores de 512 bytes. Documentamos el esquema probado sin incluir un grabador de discos.

| Partición | Sector inicial | Sectores | Etiqueta | Formato |
| --- | ---: | ---: | --- | --- |
| 1, activa | 2048 | 262144 | PHJ00BOOT | ext2 |
| 2 | 264192 | 2881536 | PHJ00ROOT | ext4 |

Prepará una raíz Debian Bookworm armhf con debootstrap y emulación ARM si hace falta. Incluí systemd-sysv, udev, dbus, e2fsprogs, kmod, iproute2, ca-certificates, wpasupplicant y firmware-brcm80211 desde Debian con non-free-firmware habilitado. Copiá los módulos compilados en la raíz, usá [fstab](../../config/fstab), configurá una cuenta local y habilitá serial-getty@ttyGS0.service. Evitá guardar contraseñas predeterminadas y credenciales privadas en las imágenes.

La primera partición contiene `zImage`, `tegra20-ventana.dtb`, `boot.scr` y `phj00-maint-initramfs.cpio.gz`. Generá los dos últimos archivos en una carpeta de compilación nueva desde la raíz del proyecto:

```sh
mkdir -p build
bash tools/make-initramfs.sh /ruta/a/busybox-arm-estatico build/phj00-maint-initramfs.cpio.gz
mkimage -A arm -O linux -T script -C none -n PHJ00 -d boot/boot.cmd build/boot.scr
```

Usá un BusyBox ARM estático de confianza con ash, sleep, mount, cat, mkdir y switch_root. Si cambia el sector inicial o la numeración de dispositivos, ajustá [init](../../boot/init). El primer intento con una sola partición ext3 terminó en el error VFS -30. Con el esquema de arriba llegamos a Debian.

## Perfil experimental BT2

Partí del entorno de compilación anterior con LINUX_TREE definido. El perfil bt2 usa la revisión de [snd-rane-sl3](https://github.com/nvgeele/snd-rane-sl3) fijada en config/sources.tsv. El script aplica el parche local a una copia del controlador. La API de ALSA de este kernel requiere asignar y liberar explícitamente el búfer vmalloc. El parche también espera que terminen las transferencias USB antes de liberar la memoria.

```sh
git clone https://github.com/nvgeele/snd-rane-sl3.git
export SL3_TREE="$PWD/snd-rane-sl3"
bash tools/build-kernel.sh bt2
```

El perfil conserva UART Broadcom, agrega zram con LZO y compila snd-usb-audio y snd-rane-sl3 como módulos separados. El segundo declara el ID USB 1cc5:0001. Zram necesita configuración de swap después de arrancar BT2.

El archivo [bt02.cmd](../../boot/bt02.cmd) requiere la instalación eMMC de prueba y su /internal.gz. Se reserva para un arranque optativo desde RAM. Carga /bt2/zImage y /bt2/phj00-bt.dtb, bloquea el inicio automático de bluetooth.service y la carga por alias de hci_uart durante ese arranque. No reemplaces boot.scr. La causa del bloqueo observado al usar power on sigue sin confirmar.

### Primer arranque BT2

Con el selector temporal por APX, uname confirmó el sufijo -phj00-bt2. Se recuperaron SSH por Wi-Fi, batería y rotación sin unidades fallidas. Bluetooth permaneció inactivo. snd_rane_sl3 cargó sin la interfaz conectada. Verificamos una escritura y lectura idénticas de 512 KiB en zram vacía antes de reinicializarla. Activamos 512 MiB con LZO y prioridad 100 solo para este arranque. La prioridad de swap es independiente de vm.swappiness, que conservó el valor 60.

La SL3 apareció en USB 2-1 a 480 Mb/s. ALSA conservó Ventana y agregó RaneSL3. Con las salidas silenciadas, un usuario común reprodujo silencio durante 2 y 10 segundos. Se completaron 12 012 URB por sentido sin discontinuidades ni errores de búfer. Las transferencias de entrada aportan sincronización y no demuestran captura de audio.

```sh
aplay -D hw:RaneSL3,0 -t raw -f S24_3LE -c 6 -r 48000 --period-size=1024 --buffer-size=4096 -d 10 /dev/zero
cat /proc/asound/RaneSL3/statistics
```

## Surco en eMMC y prueba N-Trig

La tablet de desarrollo selecciona BT2 mediante una copia verificada de bt02.scr en /boot/boot.scr. El selector anterior quedó en /boot/boot-pre-bt2.scr junto a los binarios originales. El kernel conserva su sufijo de versión para encontrar los módulos. Bluetooth sigue bloqueado. Tras probar tc01.scr por APX, lo copiamos a /boot/boot.scr y conservamos BT2 en /boot/boot-pre-touch.scr.

El [código de la placa](https://github.com/Koshu/thinkpad_tablet_jb_kernel/blob/271082d9581abcedf2ccbb0981ab8f375c457376/arch/arm/mach-tegra/board-ventana.c#L644-L675) asigna al N-Trig SPI1, CS0, modo 0, 3 MHz, PA5, PQ7 y PV6. Compilamos drivers/ntrig como módulo externo contra la compilación exacta de BT2. El módulo con control de alimentación resolvió los 35 símbolos. El lector experimental usa los límites provisionales 9600 × 7200 del controlador original. Hay que verificar contactos, esquinas y rotación antes de habilitarlo por defecto.

La configuración conf_ate de Ventana volvía a poner SPID y SPIE en alta impedancia. Con ese estado las lecturas daban ceros aunque el contador de SPI avanzara. El perfil de Surco deja SPID y SPIE como salidas y SPIF como entrada. El panel respondió con la firma A5 5A E7 7E y tramas de seis contactos de 100 bytes. Durante un arrastre, el primer byte del contacto valía 07 y el byte 11 permanecía en 01. Usamos el bit de contacto de la punta para decidir si el dedo sigue apoyado.

El módulo se instala en extra/surco_touch.ko bajo el directorio de módulos de BT2. Después de depmod, /etc/modules-load.d/surco-touch.conf carga surco_touch. El servicio surco-panel restaura el estado al iniciar. Desvincular el dispositivo demoró unos tres segundos en X. Mantener el nodo y controlar solo el panel redujo el tiempo de escritura de encendido a 528 ms más 50 ms antes de la primera lectura. El tiempo hasta el primer toque depende del sensor.
