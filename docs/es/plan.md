# Surco — Perfil de uso

[Inicio](../../README.es.md) · [English](../en/plan.md) · [Hitos](roadmap.md)

Lista abierta para la versión 1.0. El orden propuesto permite recuperar el acceso antes de cambiar controladores. Las casillas se marcan después de probar cada función en la tablet.

## 1. Consolas y acceso

- [ ] Arrancar en `multi-user.target`. Mantener tres inicios de sesión locales independientes en tty1, tty2 y tty3. La consola USB ttyGS0 es adicional. Comprobar que cada sesión conserva un proceso al cambiar y volver.
- [ ] Medir con `showkey` o `evtest` qué envía la funda. Probar Alt+F1/F2/F3 en texto y Ctrl+Alt+F1/F2/F3 desde X. Si faltan teclas de función, elegir combinaciones después de medirlas. Reservar otra VT para X.
- [ ] Instalar y validar `less`, `vim`, `kbd`, `evtest`, `alsa-utils` (alsamixer, aplay y arecord), `openssh-client` y `openssh-server`. Mantener el servidor SSH apagado hasta que se decida habilitar el acceso con clave pública. Cambiar la contraseña inicial de laboratorio antes de exponer SSH.
- [ ] Probar desde consola `wpa_cli`, `iw`, `rfkill` y `bluetoothctl`. Mantener la configuración Wi-Fi privada fuera de Git. Verificar DHCP, DNS y reconexión tras dos arranques. Se habilitó udhcpc en la SD. No activar dos clientes DHCP a la vez.

## 2. Entrada y Bluetooth

- [x] BT1 arrancó desde SD. Linux identificó BCM4329B1, cargó la revisión 0522 y BlueZ indicó que hci0 estaba encendido.
- [ ] Confirmar detección, emparejamiento autorizado, reconexión y funcionamiento simultáneo con Wi-Fi. No hay un resultado confirmado de la primera búsqueda.
- [ ] Enumerar eventos del táctil, lápiz y botones físicos. Verificar coordenadas en las cuatro esquinas y rotación en X. Registrar pulsación corta y larga sin asignar acciones hasta decidirlas.

## 3. Audio y DJ

- [x] BT2 compilado para ARMv7. Se resolvieron los 65 símbolos requeridos por la SL3.
- [x] SL3 física detectada y reproducción de silencio en seis canales a 48 kHz.
- [ ] Validar captura, salida analógica y desconexión en caliente.
- [ ] Confirmar la interfaz con lsusb, aplay -l y arecord -l. Medir canales, latencia y cortes en captura y reproducción simultáneas con el hardware real.
- [ ] Compilar [DJCMD](https://github.com/djcmd-project/djcmd) para armhf. Probar reproducción, preescucha y controles en una consola sin X.
- [ ] Probar [xwax](https://xwax.org/) en X con la interfaz, señal de control y salida de audio. Registrar el consumo y los cortes antes de ajustar búferes.

## 4. Gráficos bajo demanda

- [ ] Probar Xorg, xinit y Openbox con un usuario normal. Usar `exec openbox-session` en su .xinitrc. Iniciar con `startx`, sin gestor de inicio gráfico automático. Volver a texto al cerrar Openbox.
- [ ] Comparar NetSurf, Falkon y Midori según disponibilidad en armhf. Empezar con NetSurf y medir memoria, estabilidad y compatibilidad con los sitios necesarios. No dar por disponibles los tres.
- [ ] Medir el espacio libre y simular instalaciones con `apt-get -s`. Si el espacio de la SD de 2 GB no alcanza, probar una SD mayor antes de tocar la eMMC.

## 5. USB y recuperación

- [ ] Identificar los puertos por separado. La funda ya usó un controlador host. El puerto de consola está fijado a peripheral en el DTB.
- [ ] Objetivo final de host por defecto donde la electrónica lo permita. Verificar OTG, alimentación VBUS y controladores antes de conectar dos equipos. Conservar APX y una vía de rescate conocida.
- [ ] Evaluar un selector host/TTY desde consola solo si el controlador expone cambio de rol. En caso contrario, probar dos perfiles de arranque con reinicio. Probar primero SSH y una TTY local. No ejecutar el cambio desde la única conexión que se va a cortar.
