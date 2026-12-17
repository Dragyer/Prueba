# Proposal

## Why

La R del CRUD: el usuario necesita ver qué hay dentro de una carpeta de `carpetas` sin salir de la herramienta, con las mismas garantías de confinamiento que el resto de comandos.

## What Changes

- Nuevo subcomando `prueba read [ruta]`, que lista el contenido directo de una carpeta: un solo nivel, como `ls`.
- Sin ruta, lista la raíz de `carpetas`.
- Muestra carpetas, archivos y enlaces simbólicos, cada uno marcado según su tipo. Los enlaces se muestran pero nunca se siguen.
- Si la ruta no existe, es un archivo o pasa por un enlace simbólico, el comando falla con los errores comunes de la base.
- Documentación en `docs/comandos/read.md`.

Fuera de alcance: listar en árbol o de forma recursiva, tamaños, fechas o permisos, y ver el contenido de archivos.

## Capabilities

### New Capabilities
- `folder-read`: listado del contenido de una carpeta desde la CLI.

### Modified Capabilities

Ninguna. Se apoya en `folder-sandbox` y `cli-interface` (cambio `add-cli-base`) sin cambiar sus requisitos.

## Impact

- Código: nuevo módulo `src/prueba/commands/read.py`, que la CLI descubre sola. No se toca ningún archivo compartido.
- Tests: `tests/test_read.py`.
- Docs: `docs/comandos/read.md`.
