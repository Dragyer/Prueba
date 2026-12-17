# Proposal

## Why

La U del CRUD: el usuario necesita cambiar el nombre de una carpeta o moverla a otra ubicación dentro de `carpetas`, sin poder sacar nada de ahí ni pisar una carpeta que ya existe.

## What Changes

- Nuevo subcomando `prueba update <origen> <destino>`, que renombra o mueve una carpeta. Las dos rutas son relativas a `carpetas`.
- Si el destino está en la misma carpeta padre, es un cambio de nombre. Si no, la carpeta se mueve con todo su contenido.
- El origen tiene que ser una carpeta que exista. El destino no puede existir, y su carpeta padre sí.
- Nunca sobrescribe nada, ni siquiera una carpeta vacía.
- No permite mover una carpeta dentro de sí misma.
- Documentación en `docs/comandos/update.md`.

Fuera de alcance: renombrar o mover archivos, copiar, crear las carpetas intermedias del destino y sobrescribir con una opción.

## Capabilities

### New Capabilities
- `folder-update`: cambio de nombre y movimiento de carpetas dentro de `carpetas` desde la CLI.

### Modified Capabilities

Ninguna. Se apoya en `folder-sandbox` y `cli-interface` (cambio `add-cli-base`).

## Impact

- Código: nuevo módulo `src/prueba/commands/update.py`. No se toca ningún archivo compartido.
- Usa la llamada al sistema `renameat2` de Linux a través de `ctypes`. No añade dependencias.
- Tests: `tests/test_update.py`. Docs: `docs/comandos/update.md`.
