# Proposal

## Why

Cada operación del CRUD (crear, leer, actualizar y borrar) se desarrolla en su propia rama y se juntará después en `dev`. Todas necesitan lo mismo: el confinamiento a `carpetas`, la CLI en español y los errores comunes. Si cada rama trae su propia copia, al juntarlas habrá conflictos. Este cambio deja esa base en `dev`, sin ninguna operación.

## What Changes

- Confinamiento a `carpetas` (validación de rutas y recorrido sin seguir enlaces simbólicos), tal como se diseñó en `add-create-folder`, más un error común para las rutas que no existen.
- CLI `prueba` que descubre sola los subcomandos: cada operación es un módulo de `prueba/commands/`. Así cada rama añade su archivo sin tocar ninguno compartido.
- Mensajes en español (incluidos los de `argparse`) y códigos de salida 0, 1 y 2.
- Errores comunes: ruta no válida, enlace simbólico, no existe, ya existe, no es una carpeta, raíz del proyecto no encontrada y error del sistema.
- `.gitignore`, pytest como dependencia de desarrollo, README general y `docs/comandos/` para la documentación de cada comando.

Fuera de alcance: cualquier operación concreta. Cada una llega en su rama.

## Capabilities

### New Capabilities
- `folder-sandbox`: confinamiento de todas las operaciones a `carpetas`.
- `cli-interface`: comportamiento común de la CLI (subcomandos, idioma y códigos de salida).

### Modified Capabilities

Ninguna.

## Impact

- Código: `src/prueba/` con `cli.py`, `sandbox.py`, `errors.py` y el paquete vacío `commands/`.
- La rama `feature/create` tiene su propia versión de estos archivos. Hay que adaptarla a esta base (mover `create` a `prueba/commands/create.py` y quitar de su cambio la spec `folder-sandbox`) para que se junte con `dev` sin conflictos.
