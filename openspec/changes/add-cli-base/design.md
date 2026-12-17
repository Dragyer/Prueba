# Design

## Context

La lógica de confinamiento, la CLI en español y los errores ya se diseñaron y se implementaron en la rama `feature/create` (cambio `add-create-folder`). Este cambio los saca a `dev` sin la operación de crear, para que las ramas de cada operación partan de la misma base.

Las decisiones de `add-create-folder` se mantienen y no se repiten aquí: `argparse` traducido sustituyendo `argparse._`, `carpetas` localizado a partir del paquete con comprobación de `pyproject.toml`, recorrido con descriptores de directorio y `O_NOFOLLOW`, y excepciones con el mensaje en español capturadas por la CLI.

## Goals / Non-Goals

**Goals:**
- Que las ramas de las cuatro operaciones se puedan juntar en `dev` sin conflictos en archivos de código.

**Non-Goals:**
- Implementar ninguna operación.

## Decisions

### 1. Un módulo por comando, descubierto automáticamente
`prueba/commands/` es un paquete. La CLI recorre sus módulos con `pkgutil.iter_modules`, en orden alfabético, y llama a `register(subparsers)` en cada uno. Cada módulo añade su subparser y fija `handler` con `set_defaults`.

El handler recibe `(args, carpetas_dir)` y devuelve el mensaje de confirmación. La CLI calcula `carpetas_dir` una sola vez, captura `FolderManagerError` y decide el código de salida. La lógica de la operación vive en el mismo módulo como una función que recibe `base_dir` y no imprime, para poder probarla sin la CLI.

- Alternativa: una lista de comandos en `cli.py`. Descartada porque cada rama añadiría una línea en el mismo sitio y habría un conflicto en cada merge.
- Alternativa: entry points de paquete. Es demasiado para cuatro comandos internos.

### 2. Errores comunes en `errors.py`
Se incluyen ya `FolderNotFoundError` y `AlreadyExistsError`, que necesitan varias operaciones (read, update y delete; create y update). Si los añadiera cada rama, chocarían en `errors.py`. Los errores que use una sola operación se definen en el módulo de esa operación.

### 3. Documentación por comando
El README describe solo lo general. Cada comando se documenta en `docs/comandos/<comando>.md`, por la misma razón: así no se edita un archivo compartido.

## Risks / Trade-offs

- [El descubrimiento automático importa cualquier módulo que aparezca en `prueba/commands/`] → Es código del propio proyecto. Un módulo sin `register` falla al arrancar, y eso se ve enseguida en los tests.
- [`feature/create` ya está publicada con otra estructura] → Se adapta con un merge de `dev` y un commit nuevo, sin reescribir su historia.
