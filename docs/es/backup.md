# Surco — Cómo leer el respaldo de la eMMC

[Inicio](../../README.es.md) · [English](../en/backup.md)

En nuestra tablet la SD extraíble apareció como mmcblk1 y la MBG8FA de 32 GB como mmcblk2. Los nombres pueden cambiar. Comprobá el tipo, la capacidad y los montajes en tu equipo. Debian corría desde la SD y mantuvimos desmontada la memoria interna durante la copia.

## Qué contiene cada archivo

| Área | Formato en la Mac |
| --- | --- |
| Área de usuario, 62.521.344 sectores de 512 bytes | 954 archivos gzip de 32 MiB descomprimidos cada uno, numerados por posición en MiB de 00000 a 30496 |
| boot0 y boot1 | Dos gzip separados de 512 KiB descomprimidos cada uno |
| Integridad | Cada línea de SHA256-uncompressed.txt contiene un SHA-256 y el nombre del archivo sin .gz |

La herramienta privada de captura transfirió los bloques por la consola serie USB y comparó los hashes en ambos extremos. Volvió a leer cada archivo comprimido antes de registrarlo en el manifiesto. Reintentó las lecturas interrumpidas. Depende de esta tablet concreta y quedó fuera del repositorio.

Ejecutá el verificador sobre una carpeta local externa al repositorio. Lee el manifiesto una vez y comprueba solo las entradas que había en ese momento.

```sh
python3 tools/verify_backup.py /ruta/al/PHJ00-backup
```

El código de salida 0 indica que coinciden los 956 archivos esperados. El 2 acompañado de un recuento verificado indica una copia parcial. El 1 señala un error de lectura o verificación. El hash final abarca el área de usuario descomprimida en orden. Conservá por separado las dos áreas de arranque y guardá otra copia confiable del manifiesto.

## ¿Podemos leer Android?

Sí. En esta unidad encontramos un sistema de archivos de 500 MiB a partir del byte 28.311.552. Reconstruimos ese tramo desde los bloques verificados y lo leímos con debugfs. Encontramos Android 4.0.3, 125 APK y la calibración de radio. Ese tramo corresponde al sistema. Los datos personales requieren identificarlos por separado. La posición puede variar en otros equipos.

Verificar la copia no garantiza que una restauración arranque. Este formato excluye RPMB, fusibles físicos y claves del dispositivo. Conservá la tablet original hasta probar la recuperación. Evitá publicar respaldos, datos personales o firmware extraído.
