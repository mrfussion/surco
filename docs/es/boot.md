# Surco — De APX al inicio de sesión de Debian

[Inicio](../../README.es.md) · [English](../en/boot.md) · [Compilación](build.md)

Probamos esta secuencia con la SD preparada y un BCT funcional para PHJ00. Verificá la placa antes de empezar. La ThinkPad Tablet 2 y otros modelos de Lenovo requieren archivos diferentes. El [respaldo](backup.md) es independiente del arranque desde SD.

## Antes de encender

- Usá una tablet cargada, un cable de datos, la funda con teclado y una SD con [dos particiones](build.md). Conservá en la Mac los archivos de arranque que ya funcionan.
- Conseguí un BCT verificado para tu placa. Configura la memoria antes de que se inicie U-Boot. El BCT del repositorio de referencia difiere del que usamos. No probamos intercambiarlos basándonos solo en el nombre del producto.
- Entrá en APX con la secuencia de recuperación de tu revisión. Verificamos la conexión con los comandos siguientes. Aún falta documentar una secuencia de botones reproducible.

## Cargar U-Boot en RAM

En macOS, ajustá las tres rutas a los archivos locales. Comprobá que figure un único dispositivo APX. El identificador USB de producto del Tegra 2 probado fue 0x7820.

```sh
ioreg -p IOUSB | grep APX
TEGRARCM=./tegrarcm
BCT=./thinkpad-phj00.bct
UBOOT=./u-boot-phj00.bin
"$TEGRARCM" --bct="$BCT" --bootloader="$UBOOT" --loadaddr=0x108000 --usb-timeout=5000
```

La dirección corresponde a la imagen combinada de Tegra, incluido SPL. El envío exitoso confirma la transferencia. Esperá la pantalla LCD o el dispositivo serie USB para verificar que arrancó Linux. Si se carga el miniloader pero falla la consulta de plataforma, comprobá que siga apareciendo APX antes de reintentar. Evitá cualquier comando de grabación interna.

## Inicio desde SD

El [script de inicio](../../boot/init) espera seis segundos, comprueba la SD y el inicio de la partición, monta la raíz en solo lectura y entrega PID 1 a systemd. Si falla una comprobación, el arranque se detiene. Apagá la tablet y revisá la SD en otra computadora. Esta variante aún requiere prueba física.

Abrí una sola sesión serie en iTerm2, reemplazando el puerto por el que aparezca en la lista.

```sh
ls /dev/cu.usbmodem*
screen /dev/cu.usbmodemXXXX 115200
```

Usá la cuenta configurada al preparar la SD. Elegí una contraseña privada en el equipo. En Debian comprobá lo siguiente.

```sh
tty
findmnt -no SOURCE /
findmnt -no SOURCE /boot
systemctl is-system-running
systemctl --failed --no-pager
```

En nuestra tablet vimos ttyGS0, mmcblk1p2, mmcblk1p1 y finalmente running, sin unidades fallidas. Al principio puede aparecer starting mientras se inicializa la entropía. Revisá `systemctl list-jobs` antes de dar por congelado el sistema.

## Recuperación

Si se pierden letras, comprobá si otra consola o un getty también lee ttyGS0. Cerrá el lector duplicado antes de volver a probar. Evitá usar una consola interactiva durante la transferencia binaria del respaldo. Para apagar Debian, ejecutá `systemctl poweroff` y esperá que se apague la tablet antes de retirar la SD.

## U-Boot compacto probado por APX

En esta unidad, boot0 mide 524.288 bytes. La imagen inicial de 555.008 bytes excede esa capacidad. Al desactivar EFI_LOADER y CMD_BOOTEFI y regenerar la configuración con olddefconfig, el binario u-boot-tegra.bin quedó en 489.996 bytes. Con el BCT propio de la tablet y cbootimage para Tegra 20, la imagen ocupa 506.880 bytes. Verificamos que el binario aparece íntegro en el desplazamiento 16.384.

Para la prueba en RAM, usá el binario u-boot-tegra.bin con el BCT por separado y la SD de rescate. Comprobá el inicio de Debian y la consola USB. Antes de escribir en la eMMC hay que revisar también la segunda entrada del BCT, que aún apunta al cargador original en el bloque 384. Una prueba por APX solo valida la ruta de carga por USB.

La prueba con el binario compacto llegó a Debian 12 desde la SD. Verificamos ttyGS0, systemd en estado running, cero unidades fallidas y DHCPv4 por Wi-Fi.

## Instalación interna experimental

En nuestra MBG8FA de 62.521.344 sectores de 512 bytes reemplazamos los datos de Android. La nueva tabla MBR usa una partición activa ext2 PHJ00EMBOOT de 128 MiB desde el sector 4.892.672 y una ext4 PHJ00EMROOT de 27,3 GiB desde el sector 5.154.816. Estos valores dependen de la unidad. La SD conserva sus propias etiquetas. No arranques Android después de este cambio porque podría reinicializar la zona de datos.

U-Boot identifica la eMMC como mmc0 en el árbol de dispositivos de esta placa. Linux usa mmcblk2. El initramfs interno comprueba tipo MMC, modelo y sector inicial antes de montar la raíz. La prueba de encendido autónomo sigue pendiente.

## Login en consola

Con el paquete linuxlogo instalado, ejecutá `sh config/console/make-issue.sh` y revisá la salida antes de usarla como /etc/issue. Guardá una copia del archivo anterior. El banner muestra datos fijos de esta PHJ00 y agetty completa el kernel y la terminal. Aplicá con `agetty --reload`.

Instalá config/console/phj-login.service en /etc/systemd/system y ejecutá `systemctl enable --now phj-login.service`. Antes del login desactiva ignore_loglevel y limita todas las consolas a mensajes críticos o más graves. El registro completo sigue disponible con `dmesg`.
