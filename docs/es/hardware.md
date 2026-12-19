# Surco — Notas de hardware

[Inicio](../../README.es.md) · [English](../en/hardware.md)

## Wi-Fi · Broadcom BCM4329

El identificador SDIO fue `02d0:4329`. Debian aportó el firmware binario. En la partición de sistema del Android original encontramos la calibración en `/etc/nvram_4329.txt`, ruta relativa a esa partición. Verificamos el archivo tras transferirlo y lo dejamos en `/lib/firmware/brcm/brcmfmac4329-sdio.txt` en la SD de Debian. Usá los datos de tu propia placa. Excluimos del repositorio la calibración, las direcciones de radio y los binarios del fabricante.

Al recargar brcmfmac apareció wlan0. El controlador siguió informando algunas operaciones no admitidas. Confirmamos la conexión asociando la tablet, transfiriendo datos por IPv6 y renovando la concesión IPv4. Tras la prueba en RAM, guardamos la configuración en la SD con permisos 0600 y habilitamos los servicios. Falta comprobar el reinicio.

| Síntoma | Qué nos sirvió |
| --- | --- |
| Falta el módulo de Wi-Fi | Comparar `uname -r`, `ls /lib/modules` y `modinfo brcmfmac`. Instalar los módulos correspondientes antes de ejecutar depmod. |
| Carga el firmware pero falta wlan0 | Revisar en `dmesg` el nombre de la calibración solicitada. El binario solo resultó insuficiente. |
| Conexión establecida sin IPv4 | Revisar `wpa_cli -i wlan0 status`, `ip -br addr` y `networkctl list`. Networkd mostraba unmanaged. Funcionó udhcpc de BusyBox con un script que aplica la concesión. |
| Modo de emergencia esperando PHJ00BOOT | Comprobar ambas etiquetas con blkid. Instalar udev y volver a detectar los dispositivos restableció los enlaces. wpa_supplicant también necesitó D-Bus. |

## Bluetooth · Experimento BT1

Android ejecutaba brcm_patchram_plus en ttyHS2. Su kernel asociaba las señales de apagado, activación del dispositivo y activación del anfitrión a los GPIO 160, 161 y 166. [El árbol de prueba](../../boot/phj00-bt.dts) los interpreta como PU0, PU1 y PU6 y selecciona UARTC. Falta confirmar en hardware la asignación y las polaridades activas en alto.

BT1 habilita serdev, H4 y el controlador UART de Broadcom. Este kernel usa el identificador compatible de BCM4330 para seleccionar el controlador común. Ese segundo identificador permite probarlo y no confirma la revisión del chip. Limitamos la primera prueba a 115200 baudios. Android usaba hasta 3000000. Linux asocia la subversión 0x4217 a BCM4329B1.hcd. Verificá el nombre solicitado antes de usar el bcm4329.hcd de tu Android.

En un arranque de prueba desde SD, con el DTB experimental y sus módulos, revisá `modinfo hci_uart`, `dmesg | grep -Ei 'bluetooth|brcm|bcm|uart'` y `bluetoothctl list` tras instalar BlueZ. Probá el emparejamiento, la coexistencia con Wi-Fi y el acceso USB antes de adoptar esta compilación.

Instalamos BlueZ 5.66, los módulos BT1 y el firmware en la SD. Verificamos por SHA-256 los archivos de prueba y que el script original no cambió. El cargador alternativo en RAM busca `bt01.scr`, que selecciona `zImage-bt1` y `phj00-bt.dtb`. Para volver al arranque anterior, cargar el U-Boot original por APX. BT1 arrancó en la tablet. Linux detectó BCM4329B1 y cargó la revisión 0522. BlueZ informó que hci0 estaba encendido. Falta validar el emparejamiento.


## Consolas y red en la SD

Habilitamos `getty@tty1`, `getty@tty2` y `getty@tty3` junto con `serial-getty@ttyGS0`. Se verificaron los tres servicios locales activos y habilitados. La selección con la funda se prueba por separado. El destino predeterminado es `multi-user.target`.

La unidad [phj-dhcp](../../config/network/phj-dhcp.service) requiere `wpa_supplicant@wlan0`, un BusyBox ARM con udhcpc y el [script de concesión](../../config/network/lease) ejecutable en /usr/local/lib/phj. El archivo privado /etc/wpa_supplicant/wpa_supplicant-wlan0.conf usa root:netdev y permisos 0640. Nunca lo agregues al repositorio. Verificá la máscara de tu red si el cliente omite el prefijo, porque el script usa /24 como valor de reserva. En cada concesión o renovación el script genera /etc/resolv.conf con los DNS anunciados por DHCPv4, sin servidores de respaldo fijos. Al perder la concesión elimina esas entradas. Requiere un resolv.conf regular sin otro gestor. No ejecutes dos clientes DHCP simultáneos.

## Teclado de la funda Lenovo

La funda USB 1241:0003 expone un teclado y controles multimedia. Las reglas de [config/folio](../../config/folio) seleccionan ambas interfaces por sus enlaces estables. La instalación usa triggerhappy, alsa-utils, playerctl, libpam-systemd y dbus-user-session. Dejamos enmascarados triggerhappy.service y triggerhappy.socket para evitar acciones duplicadas. La instancia phj-folio de cada interfaz funciona sin Xorg y ejecuta las reglas como root. Mantené los archivos bajo control de root.

Editá /etc/phj00/keys.conf (1 para pulsar, 2 para repetir) y ejecutá `systemctl restart 'phj-folio@*.service'`. El script /usr/local/lib/phj/folio controla Digital Playback Volume de Ventana en pasos de 2,25 dB con tope de 0 dB. Silencio guarda el nivel en /run y una segunda pulsación lo restaura. Verificamos físicamente bajar volumen de 96 a 93 en ambos canales. Para anterior, pausa/reproducción y siguiente hace falta una sesión local activa con un reproductor MPRIS. Falta probar esas tres teclas con música.

Los botones de volumen integrados usan `gpio-keys` y comparten el control de audio con la funda. La instancia independiente solo procesa volumen para preservar los atajos de la tablet. Desde la raíz del repositorio, ejecutá como root y reiniciá la tablet.

```sh
install -m 0644 config/folio/volume.conf /etc/phj00/
install -m 0644 config/folio/phj-volume@.service /etc/systemd/system/
install -m 0644 config/folio/92-phj-volume.rules /etc/udev/rules.d/
```

En las consolas de texto phj-vt.service carga /etc/phj00/console.map para cambiar a tty1, tty2 y tty3 con Ctrl+Alt+1, 2 y 3. KEY_HOMEPAGE vuelve a tty1. KEY_ZOOMOUT y KEY_ZOOMIN cambian el brillo entre 1 y 7 mediante /usr/local/lib/phj/brightness. KEY_BRIGHTNESS_CYCLE recorre esos niveles si el teclado envía ese evento. El control del panel se probó de 6 a 5 y de vuelta a 6. Falta confirmar los símbolos físicos.

La tecla Ctrl/Menú de la funda enviaba KEY_MENU (c0040). La regla 91-phj-ctrl.rules la convierte en Ctrl izquierdo solo para esa interfaz Lenovo. Con Ctrl real, Ctrl+Alt+←/→ necesitaba su propio mapeo en console.map. Conservamos Alt+←/→ para recorrer consolas y Ctrl+Alt+1/2/3 para elegir una directamente. Los mapas de loadkeys se aplican en modo texto.

## Batería y rotación en la PHJ00

El comando `bateria` muestra la carga y la relación entre capacidad plena y de diseño. phj-battery consulta cada 30 segundos el controlador original de esta placa por SMBus, sin enviar órdenes de carga. La dirección 0x58 en el canal 1 del multiplexor i2c-1 corresponde a /dev/i2c-5 en el kernel probado. Las lecturas de palabra son 0 (porcentaje), 3 (corriente con signo), 7 (capacidad plena) y 8 (diseño). El signo negativo coincidió con la descarga del 58 al 57 %. Falta verificar con cargador. Se avisa por wall al 15 y al 7 % durante la descarga. No se apaga automáticamente. Este lector no implementa una batería de UPower.

phj-rotate usa kxcjk-1013 para el KXTF9 y el evento 153 de gpio-keys. Con la funda se observó X positivo, aproximadamente 450 cuentas. Ignora posiciones planas y diagonales. El botón alterna entre conservar el ángulo y seguir el sensor. `rotacion` muestra el estado, `rotacion alternar` requiere sudo. El bloqueo se reinicia al arrancar. fbcon rota las consolas y phj-xrotate aplica RandR como usuario de Openbox. Probamos el bloqueo con el botón físico y el giro de la consola en ambos sentidos entre vertical y horizontal. Falta verificar la orientación en el dock, la sesión X y el mapeo táctil.

Los archivos están en [config/tablet](../../config/tablet). Instalá los dos .py en /usr/local/lib/phj, las unidades en /etc/systemd/system y phj-accel.conf en /etc/modules-load.d. Instalá bateria, rotacion y phj-xrotate como ejecutables en /usr/local/bin. Usá `systemctl daemon-reload`, `modprobe kxcjk-1013` y `systemctl enable --now phj-battery phj-rotate`. Requiere Python 3, xrandr y la misma placa y topología de buses.

## Panel en Bash y bienvenida

Instalá config/tablet/prompt.bash en /usr/local/lib/surco/prompt.bash y agregá esta línea al final de /etc/skel/.bashrc para las cuentas nuevas de Bash. Para una cuenta existente, usá su ~/.bashrc.

```bash
[[ ! -r /usr/local/lib/surco/prompt.bash ]] || . /usr/local/lib/surco/prompt.bash
```

El panel se dibuja antes de cada prompt local de Bash con TERM=linux y al menos 54 columnas. Conserva PS1, usa órdenes internas de Bash y muestra la última lectura publicada. Usá `SURCO_PANEL=down`, `SURCO_PANEL=off` o `SURCO_PANEL=up` en la sesión. El dibujo ocupa 53 celdas y puede reemplazar texto. No se actualiza mientras corre otro programa.

En /etc/issue conservamos el logo de Debian, el título «Surco  |  Lenovo ThinkPad Tablet» y la línea `Consola \l`. El archivo config/console/10-uname reemplaza el generador de bienvenida del mismo nombre en /etc/update-motd.d. El sufijo del kernel se conserva para uname y los módulos.

En /etc/skel/.bashrc incluí `linux` en la selección de color de Debian para que las consolas locales hereden el prompt verde y azul. Guardá los respaldos fuera de /etc/skel.

## Menús de conexión

Desde el prompt de Bash local, el botón contiguo al táctil abre `surco wifi menu` (158, KEY_BACK). El siguiente abre `surco bt menu` (172, KEY_HOMEPAGE). Salí con Esc. La asignación combina config/folio/console.map y config/tablet/prompt.bash. No ejecuta acciones en segundo plano ni abre menús sobre X.

Instalá config/network/surco-radio en /usr/local/lib/surco/surco-radio con modo 0755. Instalá también config/network/dialogrc en /etc/surco/dialogrc con modo 0644 para usar fondo negro solo en estos menús. Al salir se limpia la pantalla. Usa dialog y el socket de wpa_supplicant, con `ctrl_interface=DIR=/run/wpa_supplicant GROUP=netdev`. El archivo de configuración se comparte con root:netdev en modo 0640. Solo agregá a netdev usuarios de confianza, porque pueden ver las claves y controlar la red. Para autorizar otra cuenta ejecutá `sudo adduser USUARIO netdev` y volvé a iniciar sesión con esa cuenta. Bluetooth usa el grupo bluetooth por separado.

Las redes WPA2 personales nuevas son temporales. Al seleccionar una red, wpa_supplicant deshabilita las otras hasta que se cambie de perfil o se reinicie el servicio. Si el enlace falla se intenta recuperar la selección previa. Verificá DHCP al cambiar de subred. El menú no reinicia el cliente DHCP. En BT2 Bluetooth sigue bloqueado y solo aparece un aviso. El manejo de dispositivos ya emparejados requiere un controlador operativo y sigue sin validar.
