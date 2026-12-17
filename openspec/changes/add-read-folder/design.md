# Design

## Context

Parte de la base de `dev` (cambio `add-cli-base`): `sandbox.open_carpetas` y `sandbox.open_path` abren una carpeta sin seguir enlaces y lanzan `FolderNotFoundError`, `NotADirectoryInPathError` o `SymlinkNotAllowedError`. La CLI descubre los módulos de `prueba/commands/`.

## Goals / Non-Goals

**Goals:**
- Listar sin que se pueda leer nada fuera de `carpetas` ni a través de un enlace.

**Non-Goals:**
- Paginación o formatos de salida alternativos (JSON, columnas).

## Decisions

### 1. Un solo módulo `prueba/commands/read.py`
Contiene `list_folder(base_dir, user_path) -> FolderListing` (lógica pura que no imprime), `format_listing(listing) -> str` y `register(subparsers)`. El argumento `ruta` es opcional (`nargs="?"`).

### 2. La ruta vacía significa la raíz
`parse_user_path` rechaza la ruta vacía, y está bien que lo haga para el resto de comandos. En `read`, si no se pasa ruta, no se llama a `parse_user_path` y se lista directamente el descriptor de `carpetas`. Si se pasa una ruta explícita, se valida igual que en los demás comandos (`prueba read ""` o `prueba read .` siguen siendo errores).

- Alternativa: añadir a `sandbox` un modo que acepte la ruta vacía. Habría que tocar un archivo compartido para un caso que solo usa `read`.

### 3. Listar con `os.scandir(fd)`
Con el descriptor que devuelve `open_path`, `os.scandir(fd)` lista la carpeta ya abierta: no se vuelve a resolver ninguna ruta, así que no hay ventana de carrera. El tipo de cada entrada se obtiene con `entry.is_symlink()` y `entry.is_dir(follow_symlinks=False)`. Cualquier otra cosa (archivos, sockets…) se muestra sin marca.

`os.scandir` con un descriptor lo duplica internamente, así que cerrar el descriptor de `open_path` al salir sigue siendo correcto.

### 4. Datos y formato separados
`list_folder` devuelve una estructura (ruta mostrada y entradas con nombre y tipo) que ya viene ordenada. `format_listing` produce el texto. Así los tests de la lógica no dependen del formato y es fácil añadir otros formatos más adelante.

## Risks / Trade-offs

- [Los nombres con saltos de línea o caracteres de control romperían el formato de una línea por entrada] → Se muestran con `repr` cuando contienen caracteres no imprimibles. Es un caso raro y así no se rompe la salida.
- [Una carpeta con miles de entradas produce una salida larga] → Aceptable: se puede redirigir a `less`, igual que con `ls`.
