# Tasks

## 1. Preparación

- [x] 1.1 Añadir pytest como dependencia de desarrollo con `uv add --dev pytest` y verificar que `uv run pytest --version` funciona
- [x] 1.2 Crear `.gitignore` en la raíz con `.venv/`, `__pycache__/`, `.pytest_cache/` y `carpetas/`, y verificar con `git status` que ninguno de ellos aparece como no seguido
- [x] 1.3 Crear `src/prueba/errors.py` con `FolderManagerError` y sus subclases (`InvalidPathError`, `SymlinkNotAllowedError`, `AlreadyExistsError`, `NotADirectoryInPathError`, `ProjectRootNotFoundError`), cada una con su mensaje en español, y verificar que `uv run python -c "import prueba.errors"` no falla

## 2. Confinamiento a carpetas (`folder-sandbox`)

- [x] 2.1 Implementar en `src/prueba/sandbox.py` la función pura que convierte la ruta del usuario en segmentos (rechaza rutas absolutas, `..`, NUL y rutas vacías; descarta segmentos vacíos y `.`), con tests en `tests/test_sandbox.py` que cubran cada escenario de "Rechazo de rutas no válidas" y "Rutas relativas a carpetas", y verificar que pasan con `uv run pytest tests/test_sandbox.py`
- [x] 2.2 Implementar la localización de la raíz del proyecto (`parents[2]` más la comprobación de `pyproject.toml`) y la apertura de `carpetas` (creándolo si falta, con `O_DIRECTORY | O_NOFOLLOW`, y con error si es un archivo o un enlace), con tests de "Ubicación del directorio carpetas" y "Creación automática del directorio carpetas" usando `tmp_path`, y verificar que pasan
- [x] 2.3 Implementar el recorrido seguro segmento a segmento con `dir_fd` y `O_NOFOLLOW`, con la opción de crear los segmentos que falten y el cierre de descriptores en `finally`, con tests de "Rechazo de enlaces simbólicos" (enlace hacia fuera y enlace hacia dentro de `carpetas`), y verificar que pasan y que no se crea nada fuera de `tmp_path`

## 3. Operación create (`folder-create`)

- [x] 3.1 Implementar `create_folder(base_dir, user_path)` en `src/prueba/operations.py` sobre el recorrido seguro, con tests en `tests/test_operations.py` para la carpeta simple, las intermedias inexistentes y existentes, la carpeta ya existente, un archivo con ese nombre y una intermedia que es un archivo, y verificar que pasan

## 4. CLI

- [x] 4.1 Implementar `src/prueba/cli.py` con `argparse`, el subcomando `create <ruta>` y textos propios en español; exponer `main` en `src/prueba/__init__.py`, y verificar que `uv run prueba create --help` muestra la ayuda
- [x] 4.2 Sustituir `argparse._` por la traducción al español de los textos fijos de `argparse` ("usage:", "options", "positional arguments", "show this help message and exit", "the following arguments are required" y los de subcomando inválido), con tests de `--help` y de `prueba create` sin ruta que comprueben que no aparece texto en inglés, y verificar que pasan
- [x] 4.3 Capturar `FolderManagerError` en la CLI, escribir el mensaje en la salida de error y devolver código 1; imprimir `Carpeta creada: carpetas/<ruta>` y devolver 0 si tiene éxito; mostrar la ayuda y devolver 2 sin subcomando. Añadir tests en `tests/test_cli.py` con `monkeypatch` sobre la raíz del proyecto y `capsys`, y verificar que pasan
- [x] 4.4 Documentar en `README.md`, en español, cómo ejecutar `uv run prueba create <ruta>` con ejemplos y los códigos de salida, y verificar que los ejemplos del README funcionan tal como están escritos

## 5. Verificación de integración

- [x] 5.1 Ejecutar `uv run pytest` completo y verificar que todos los tests pasan
- [x] 5.2 Probar a mano desde otro directorio (por ejemplo, `cd /tmp && uv run --project /home/felipe/practica/prueba prueba create demo/a/b`) y verificar que la carpeta aparece en `carpetas/demo/a/b` de la raíz del proyecto y que `prueba create ../fuera` y `prueba create /tmp/x` fallan con código distinto de 0 sin crear nada

## 6. Adaptación a la base de `dev`

- [x] 6.1 Hacer merge de `dev` en `feature/create`, quedarse con la versión de `dev` de `cli.py`, `sandbox.py`, `errors.py` y sus tests, y mover `create_folder` a `src/prueba/commands/create.py` con su `register`, verificando que `uv run pytest` pasa
- [x] 6.2 Pasar la documentación del comando a `docs/comandos/create.md` y quitar `specs/folder-sandbox` de este cambio (ahora está en `add-cli-base`), verificando que `openspec validate add-create-folder --strict` pasa

## Workflow follow-up

- Archivar el cambio con `/openspec-archive-change` cuando esté implementado y revisado, para que `folder-sandbox` y `folder-create` pasen a `openspec/specs/`.
