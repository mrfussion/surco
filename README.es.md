# Surco — Debian en la Lenovo ThinkPad Tablet

[English](README.md) · **Español**

Surco adapta Debian 12 armhf a la ThinkPad Tablet original (PHJ00, Tegra 2, 1 GiB). Arranca desde la eMMC en consola. Usá `startx` para abrir Openbox con tu cuenta habitual.

El sistema de prueba usa BT2. El arranque por SD y APX sigue documentado para desarrollo y recuperación. La instalación interna reemplazó Android. Todavía no distribuimos una imagen instalable.


| Componente | Qué comprobamos |
| --- | --- |
| Pantalla y entrada | Funcionan la consola LCD y la funda con teclado. Táctil probado en ScummVM. Lápiz pendiente. |
| USB | Inicio de sesión real de Debian en ttyGS0, con Bash y control de tareas. |
| Almacenamiento | La raíz y /boot se montan por etiqueta tras instalar udev. Los 956 archivos del respaldo pasaron la verificación SHA-256. |
| Wi-Fi | El BCM4329 funciona con la calibración de la propia tablet. Probamos IPv6 y DHCPv4 en una sesión. |
| Bluetooth | Desactivado en BT2 tras un bloqueo. |
| Rane SL3 | Reproducción de silencio verificada en seis canales a 48 kHz. |

## Comando surco

Ejecutá `surco` para ver la ayuda y los ejemplos. Usá `surco status` para ver el resumen. Cada sección muestra el estado en la primera línea y después las opciones. Agregá `show` para obtener solo la primera línea. Las consultas funcionan con una cuenta común. Los cambios pueden pedir sudo. El botón físico y la terminal comparten el estado del táctil. La rotación vuelve a modo automático al reiniciar.

| Comando | Función |
| --- | --- |
| `surco panel up` / `surco panel down` | Dibujar arriba o abajo a la derecha |
| `surco bat` | Batería y capacidad |
| `surco bat percent` | Solo el número de 0 a 100. Sin lectura reciente, devuelve error y deja vacía la salida estándar. |
| `surco touch [show\|on\|off\|toggle]` | Leer o cambiar el táctil |
| `surco rotary [show\|lock\|unlock\|toggle]` | Consultar o bloquear el ángulo actual |
| `surco wifi menu` | Redes cercanas y perfiles Wi-Fi |
| `surco bt menu` | Estado de Bluetooth en BT2 |
| `surco usb show` | Consultar la consola y los dispositivos host |
| `surco usb tty` | Iniciar el login serie si está inactivo |
| `surco x start` | Abrir Openbox |
| `surco x scummvm` | Abrir solo ScummVM desde una consola local |

El panel ANSI dibuja una vez y devuelve el cursor. No reserva espacio ni actualiza en segundo plano. Puede sobrescribir texto en la esquina y se desplaza con la consola. `surco panel show` devuelve una línea sin escapes. WIFI indica enlace y BT indica detección del controlador.

BT2 fija el puerto de consola en modo peripheral. `surco usb host` informa la limitación y devuelve 3 sin cambiar la conexión. La funda ya ofrece USB host.

## Por dónde empezar

1. [Hardware, recuperación y arranque](docs/es/boot.md)
2. [Versiones, compilación y esquema de la SD](docs/es/build.md)
3. [Wi-Fi, Bluetooth y diagnóstico](docs/es/hardware.md)
4. [Formato y verificación del respaldo](docs/es/backup.md)
5. [Hitos y próximas pruebas](docs/es/roadmap.md)
6. [Consolas, DJ, gráficos y USB](docs/es/plan.md)

El kernel es una versión de desarrollo de 2019 adaptada a esta placa. Todavía no probamos un kernel genérico más reciente de Debian. Evitá conectar este sistema experimental a redes no confiables. El inicio de SD publicado se detiene si falla una comprobación. Esta variante sin consola de rescate aún requiere prueba física.

Ejecutá `make check` con Bash, Make y Python 3.9+ para las pruebas locales. Antes de compartir cambios, consultá [cómo contribuir](CONTRIBUTING.md) y [créditos y licencias](NOTICE.md).

## Sesión gráfica opcional

[ScummVM compartido, NetSurf, audio y djcmd](docs/es/media.md)

[Openbox con startx desde una cuenta común](docs/es/x11.md)

## Licencia

[GPL-2.0-or-later](LICENSE) · [NOTICE.md](NOTICE.md)
