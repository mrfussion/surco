# ScummVM sin teclado y djcmd en la PHJ00

## Casita durante tres segundos

Con [X11](x11.md) y el perfil opcional instalados, mantené la casita en el login local de tty1, tty2 o tty3 para abrir ScummVM. Dentro de un juego, el mismo gesto envía Ctrl+F5 una sola vez. Soltá el botón antes de repetir. Elegí volver al lanzador para cambiar de juego o cerrá ScummVM para regresar al login. La prueba con pulsaciones simuladas desde tty2 verificó el arranque y el regreso. Una pulsación corta dejó el login en pantalla.

Cualquiera con acceso físico podrá usar ScummVM y las partidas de este perfil. La cuenta tiene su propia configuración y carece de shell de login. Reservá tty8 para el juego. El servicio solo intenta arrancar si sigue el mismo agetty y no hay Xorg activo.

En Debian 12, después de instalar los scripts de X11, ejecutá una vez como root desde la raíz de Surco.

```sh
apt-get install python3 kbd procps libxtst6 scummvm
useradd --system -U -m -d /var/lib/surco-game -s /usr/sbin/nologin surco-game
install -d /srv/surco-games
install -Dm755 config/x11/login-game /usr/local/lib/surco/login-game
install -m644 config/x11/surco-*.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now surco-login-game.service
```

Colocá tus juegos en /srv/surco-games con permisos de lectura para surco-game. Agregalos desde el lanzador. El servicio presenta la biblioteca en modo de solo lectura. La tablet de prueba usó un montaje de solo lectura de una biblioteca existente en esa ruta. Las partidas quedan en /var/lib/surco-game/.local/share/scummvm/saves. Para desactivar el acceso sin contraseña, cerrá el juego y ejecutá `systemctl disable --now surco-login-game.service`.

## Compartir biblioteca y partidas

Con ScummVM cerrado, ejecutá desde la raíz del repo como root. Este modo opcional permite que cualquiera con acceso al botón cambie la configuración y sobrescriba partidas de todos. Usalo solo en una tablet de confianza. La sesión del botón también recibe los permisos del grupo `users`.

```sh
apt-get install util-linux
install -m755 config/x11/scummvm /usr/local/bin/scummvm
install -d -o root -g users -m 2770 /var/lib/surco-scummvm /var/lib/surco-scummvm/saves
install -Dm644 config/x11/shared-library.conf /etc/systemd/system/surco-game.service.d/library.conf
systemctl daemon-reload
```

Verificá que tu cuenta figure en `id -nG` como integrante de `users`. Abrí `surco x scummvm` y agregá los juegos desde `/srv/surco-games`. El botón y los usuarios de ese grupo usan `/var/lib/surco-scummvm/scummvm.ini` y el subdirectorio `saves`. Solo se permite una sesión compartida a la vez. Ejecutar directamente `/usr/games/scummvm` omite el lanzador.

Los perfiles anteriores se conservan. Para migrar, respaldá ambos perfiles y copiá las partidas de cada `~/.local/share/scummvm/saves` sin sobrescribir ranuras existentes. Conservá los identificadores de los juegos al importar la configuración. Usá rutas accesibles para ambas sesiones. Probamos Maniac Mansion Deluxe con AGS usando los datos extraídos, incluidos los cinco archivos numerados.

## NetSurf

Instalá `netsurf-gtk`. Cerrá el navegador y ejecutá `python3 tools/setup-netsurf.py` como usuario normal desde la raíz del repo. Usá el cuadro de la página de inicio para buscar con DuckDuckGo Lite. Probamos una búsqueda en NetSurf 3.10 en la PHJ00. La barra de direcciones puede interpretar palabras como una URL. Los archivos previos se guardan con sufijo `.before-lite` en la carpeta de configuración de NetSurf.

## Audio

En la PHJ00 con WM8903 y PCM lineal, desactivar DAC Companding corrigió la distorsión de Full Throttle. El ajuste afecta toda la salida. Como root, consultá el estado y probá el cambio. Guardalo con `alsactl store Ventana` solo si querés conservar todos los niveles actuales del mezclador.

```sh
amixer -c Ventana sget 'DAC Companding'
amixer -c Ventana sset 'DAC Companding' off
```

Para juegos MIDI se probó FluidSynth con el paquete fluid-soundfont-gm, /usr/share/sounds/sf2/FluidR3_GM.sf2 y `midi_gain=100` en la sección [scummvm] del perfil correspondiente. Cerrá el programa antes de editarlo. Full Throttle usa audio digital.

## djcmd

Compilación probada en Debian 12 armhf para Cortex-A9 sin NEON. Desde la raíz del proyecto, con git instalado, ejecutá como usuario común con sudo. El [script](../../tools/build-djcmd.sh) enlaza libatomic. El código de [djcmd](https://github.com/djcmd-project/djcmd) se descarga por separado.

```sh
sudo apt-get install gcc libc6-dev libasound2-dev libncurses-dev libsqlite3-dev
tool="$PWD/tools/build-djcmd.sh"
dir=$(mktemp -d)
git clone https://github.com/djcmd-project/djcmd.git "$dir/djcmd"
cd "$dir/djcmd"
git checkout --detach 0f8830a2d886450e81e07cd7b957d6ebe4a4856f
sh "$tool" && sudo install -m755 djcmd /usr/local/bin/djcmd
mkdir -p "$HOME/.config/djcmd" "$HOME/Music"
printf '%s\n' "$HOME/Music" > "$HOME/.config/djcmd/library"
```

La última línea define la carpeta inicial. Omitila para conservar una biblioteca ya configurada. Desde la consola con acceso a ALSA, ejecutá `djcmd`. Usá j/k para navegar, Enter para cargar, espacio para reproducir y Q para salir. Se verificó la reproducción de un WAV temporal por ALSA. Quedan pendientes la mezcla simultánea y los controladores MIDI.
