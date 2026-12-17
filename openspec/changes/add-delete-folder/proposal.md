# Proposal

## Why

La D del CRUD: el usuario necesita borrar carpetas de `carpetas`. Es la operación más peligrosa, así que por defecto solo borra carpetas vacías, y borrar contenido exige pedirlo de forma explícita.

## What Changes

- Nuevo subcomando `prueba delete <ruta>`, que borra una carpeta vacía.
- Si la carpeta tiene contenido, falla salvo que se pase `--recursive` (o `-r`). En ese caso borra la carpeta con todo lo que tenga dentro.
- Con `--recursive`, los enlaces simbólicos que haya dentro se borran como enlaces: nunca se sigue uno ni se borra nada fuera de `carpetas`.
- No permite borrar el propio `carpetas`, ni archivos sueltos, ni una ruta que sea un enlace simbólico o pase por uno.
- Documentación en `docs/comandos/delete.md`.

Fuera de alcance: papelera o deshacer, confirmación interactiva y borrar archivos sueltos.

## Capabilities

### New Capabilities
- `folder-delete`: borrado de carpetas dentro de `carpetas` desde la CLI, vacías o, con `--recursive`, con su contenido.

### Modified Capabilities

Ninguna. Se apoya en `folder-sandbox` y `cli-interface` (cambio `add-cli-base`).

## Impact

- Código: nuevo módulo `src/prueba/commands/delete.py`. No se toca ningún archivo compartido.
- Tests: `tests/test_delete.py`. Docs: `docs/comandos/delete.md`.
