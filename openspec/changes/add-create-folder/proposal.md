# Proposal

## Why

El proyecto debe ser un gestor de carpetas por línea de comandos con un CRUD completo, pero todavía no tiene ninguna funcionalidad: `src/prueba/__init__.py` está vacío. Este cambio crea la primera operación del CRUD, crear carpetas, y además la base que compartirán las demás: el comando de CLI y el confinamiento de todas las rutas al directorio `carpetas`.

## What Changes

- Nuevo subcomando `create` en la CLI del proyecto (`prueba create <ruta>`), que crea una carpeta dentro de `carpetas`.
- `<ruta>` es relativa a `carpetas` y puede tener varios niveles (`fotos/2024/verano`). Las carpetas intermedias que falten se crean también.
- El directorio `carpetas` vive en la raíz del proyecto y se crea automáticamente si no existe.
- Toda ruta se valida antes de tocar el disco. Se rechazan las rutas vacías, las rutas absolutas, las que usan `..` para salir de `carpetas` y las que pasan por un enlace simbólico.
- Si la carpeta pedida ya existe, el comando avisa con un error y no cambia nada.
- Los mensajes que ve el usuario (ayuda, confirmaciones y errores) están en español. El código queda en inglés.
- El comando termina con código de salida 0 si tiene éxito y distinto de 0 si falla, para poder usarlo en scripts.

Fuera de alcance: borrar, renombrar y listar carpetas (serán cambios posteriores), crear archivos y dar soporte a sistemas distintos de Linux.

## Capabilities

### New Capabilities
- `folder-sandbox`: confinamiento de todas las operaciones al directorio `carpetas`. Cubre dónde está ese directorio, cómo se resuelven las rutas que da el usuario y qué rutas se rechazan. Lo reutilizarán borrar, renombrar y listar.
- `folder-create`: creación de carpetas desde la CLI, incluidas las carpetas intermedias, el caso de una carpeta que ya existe, los mensajes y los códigos de salida.

### Modified Capabilities

Ninguna: el proyecto todavía no tiene specs.

## Impact

- Código: `src/prueba/` pasa de un `__init__.py` vacío a tener el punto de entrada de la CLI y los módulos de validación de rutas y de creación.
- `pyproject.toml`: el comando `prueba = "prueba:main"` ya está declarado y se mantiene. La dependencia `requests` no hace falta para este cambio; no se toca.
- Sistema de archivos: aparece el directorio `carpetas/` en la raíz del proyecto. Conviene añadirlo a `.gitignore`.
- Tests: se añade una batería de tests (pytest como dependencia de desarrollo) que usa un directorio temporal en lugar del `carpetas` real.
