# Design

## Context

Parte de la base de `dev` (cambio `add-cli-base`). `sandbox.open_path` abre una carpeta sin seguir enlaces y lanza los errores comunes. En Linux, `os.rename` sobre un destino que es una carpeta vacía la reemplaza sin avisar, y la spec lo prohíbe.

## Goals / Non-Goals

**Goals:**
- Que el movimiento sea atómico y que nunca pueda sobrescribir nada, ni siquiera por una carrera entre la comprobación y el movimiento.

**Non-Goals:**
- Mover entre sistemas de archivos distintos: `carpetas` vive en uno solo.

## Decisions

### 1. Comprobación de texto antes de tocar el disco
Con los segmentos ya validados por `parse_user_path`:
- si son iguales, error "el origen y el destino son la misma carpeta";
- si el destino empieza por los segmentos del origen, error "no se puede mover una carpeta dentro de sí misma".

Como `..` y los enlaces están prohibidos, comparar los segmentos basta para detectar los dos casos. El kernel también devuelve `EINVAL` al mover una carpeta dentro de sí misma, y se traduce al mismo mensaje como segunda barrera.

### 2. Abrir los dos padres con `open_path` y renombrar con `renameat2(RENAME_NOREPLACE)`
Se abre la carpeta padre del origen y la del destino con `open_path(..., create_missing=False)`, y se comprueba con `os.stat(nombre, dir_fd=..., follow_symlinks=False)` que el origen existe y es una carpeta real. Después se llama a `renameat2(src_dir_fd, nombre_origen, dst_dir_fd, nombre_destino, RENAME_NOREPLACE)`.

- Con `RENAME_NOREPLACE`, si el destino existe la llamada falla con `EEXIST` de forma atómica, aunque el destino sea una carpeta vacía o aparezca justo antes del movimiento.
- Python no expone `renameat2`. Se llama a la función de glibc (disponible desde la versión 2.28) con `ctypes` y `use_errno=True`, y los errores se traducen como en el resto: `EEXIST` → `AlreadyExistsError`, `ENOENT` → `FolderNotFoundError`, `EINVAL` → mover dentro de sí misma, y el resto → `OperationFailedError`.
- Alternativa: `os.rename` comprobando antes que el destino no existe. Descartada por la ventana de carrera y por el reemplazo silencioso de carpetas vacías.
- Alternativa: `os.link`/`os.unlink`. No funciona con carpetas.

Si glibc no tiene `renameat2` (versiones muy antiguas), el comando falla con un error claro en español en lugar de recurrir a `os.rename`.

### 3. Errores propios en el módulo
Los errores "misma carpeta" y "dentro de sí misma" solo los usa `update`, así que se definen en `prueba/commands/update.py` como subclases de `FolderManagerError` y no tocan `errors.py`.

### 4. Mensaje según el tipo de cambio
Si los padres de origen y destino son la misma ruta, el mensaje es `Carpeta renombrada: ...`. Si no, `Carpeta movida: ...`.

## Risks / Trade-offs

- [`ctypes` llama a C directamente y un error en la firma podría corromper memoria] → La firma es simple (`int, char*, int, char*, unsigned`) y se declara de forma explícita con `argtypes` y `restype`. Los tests cubren el éxito y cada error.
- [Validar el origen con `stat` y renombrar después deja una ventana de carrera: entre medias el origen podría cambiar por un enlace] → `renameat2` mueve la entrada de directorio sin seguirla, así que en el peor caso se movería el enlace dentro de `carpetas`, nunca algo de fuera. Es aceptable.
