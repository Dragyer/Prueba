# Design

## Context

Parte de la base de `dev` (cambio `add-cli-base`). `sandbox.open_path` abre la carpeta padre sin seguir enlaces, y `parse_user_path` ya rechaza las rutas vacías, absolutas y con `..`, así que `carpetas` en sí nunca puede ser el objetivo.

## Goals / Non-Goals

**Goals:**
- Que ni un enlace simbólico ni una carrera puedan hacer que se borre algo fuera de `carpetas`.

**Non-Goals:**
- Borrado parcial controlado: si un borrado recursivo falla a mitad (por ejemplo, por permisos), lo ya borrado no se recupera.

## Decisions

### 1. Abrir el padre y actuar relativo a su descriptor
Se separan los segmentos en `padre` y `nombre`, se abre el padre con `open_path(..., create_missing=False)` y se comprueba con `os.stat(nombre, dir_fd=padre_fd, follow_symlinks=False)` que el objetivo existe y es una carpeta real. Si es un enlace, `SymlinkNotAllowedError`; si es otra cosa, `NotADirectoryInPathError`; si no existe, `FolderNotFoundError`.

### 2. Sin `--recursive`: `os.rmdir(nombre, dir_fd=padre_fd)`
`rmdir` solo borra carpetas vacías y falla con `ENOTEMPTY` de forma atómica, así que no hace falta comprobar antes si está vacía. `ENOTEMPTY` se traduce a un error propio, `FolderNotEmptyError`, con el mensaje que sugiere `--recursive`.

### 3. Con `--recursive`: `shutil.rmtree(nombre, dir_fd=padre_fd)`
En Linux, `shutil.rmtree` usa su implementación basada en descriptores (`shutil.rmtree.avoids_symlink_attacks` es `True`): recorre con `O_NOFOLLOW`, borra los enlaces como enlaces y no sigue ninguno, aunque se cambien durante el borrado. Con `dir_fd`, el punto de partida es el descriptor del padre que ya se validó, así que no se vuelve a resolver la ruta desde `carpetas`.

Los errores se recogen con `onexc`: el primero se traduce a `OperationFailedError` con la ruta, convertida a `carpetas/...`, donde falló.

- Alternativa: un recorrido propio con `os.walk(fd)`. Reimplementaría lo que `shutil` ya hace bien y está probado.

### 4. Errores propios en el módulo
`FolderNotEmptyError` solo lo usa `delete`, así que se define en `prueba/commands/delete.py` y no toca `errors.py`.

### 5. Sin confirmación interactiva
Se eligió que el contenido solo se borre con `--recursive` explícito. No se pregunta nada, así que el comando se puede usar en scripts sin quedarse esperando.

## Risks / Trade-offs

- [`--recursive` borra de forma irreversible] → Es una opción explícita y la ayuda y la documentación lo advierten. Sin la opción, una carpeta con contenido nunca se borra.
- [Entre la comprobación con `stat` y el borrado, el objetivo podría cambiar por un enlace] → `rmdir` no sigue enlaces (falla con `ENOTDIR`), y `rmtree` con `dir_fd` abre el objetivo con `O_NOFOLLOW` y falla si es un enlace. En ningún caso se borra nada fuera de `carpetas`.
