# Surco — Hitos y próximas pruebas

[Inicio](../../README.es.md) · [English](../en/roadmap.md)

Surco se comparte como código experimental antes de la versión 1.0. Todavía no hay una imagen instalable.

## 15 de diciembre de 2026 · Primer arranque desde SD

- [x] Cargar U-Boot desde una Mac por APX y llegar a la consola LCD.
- [x] Entrar en Debian sin ejecutar switch_root a mano y confirmar ambos montajes. Systemd llegó a running sin unidades fallidas.
- [x] Recuperar el sistema Android y usar su calibración para Wi-Fi. Transferir 8 MiB por IPv6 y renovar la concesión DHCPv4.
- [x] Compilar BT1 y comprobar las versiones de los módulos. Arrancó en la tablet con hci0 encendido.

## Estado al 17 de diciembre de 2026

La tablet de prueba usa Debian en eMMC con BT2. El arranque autónomo al encender sigue pendiente de verificación. Probamos la pantalla táctil con ScummVM y la reproducción silenciosa de seis canales con la Rane SL3. Bluetooth quedó desactivado tras un bloqueo.

## Antes de ofrecer una imagen instalable

1. Guardar una segunda copia del respaldo y verificar la reconstrucción en solo lectura.
2. Repetir la compilación en Linux limpio y probar el inicio desde SD sin consola de rescate en otra PHJ00.
3. Documentar la secuencia de botones APX, el arranque autónomo y la recuperación.
4. Probar Wi-Fi tras dos reinicios, lápiz, suspensión y batería. Investigar el bloqueo de Bluetooth.
5. Revisar licencias de redistribución de binarios y separar los archivos específicos de cada unidad.

Para cada actualización, registrar fecha, revisión, hardware, prueba, resultado y forma de volver atrás. Actualizar juntos los dos idiomas y la tabla de estado.

[Plan de uso y criterios de prueba](plan.md)
