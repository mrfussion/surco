# Contributing · Cómo contribuir

[English](README.md) · [Español](README.es.md)

## English

- Keep the baseline separate from experiments. Include a way back to the last working SD setup.
- Report the board revision, kernel release, boot path, steps, expected result and observed result. State whether you compiled, booted or tested a feature on hardware.
- Update both languages, run `make check` and inspect `git diff --cached`. Remove personal paths, serial numbers, network identifiers, keys and private data from logs.
- Before publishing, review every tracked file and the full history. Respect the licensing terms in NOTICE.md. Keep firmware, BCTs, dumps and credentials outside Git.

## Español

- Separá la configuración probada de los experimentos. Incluí una forma de volver a la última SD que funcionó.
- Indicá revisión de placa, versión del kernel, vía de arranque, pasos, resultado esperado y resultado observado. Aclará si compilaste, arrancaste o probaste la función en hardware.
- Actualizá ambos idiomas, ejecutá `make check` y revisá `git diff --cached`. Quitá rutas personales, números de serie, identificadores de red, claves y datos privados de los registros.
- Antes de publicar, revisá todos los archivos registrados y el historial completo. Respetá las licencias de NOTICE.md. Mantené el firmware, los BCT, las imágenes y las credenciales fuera de Git.
