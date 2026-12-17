# Tasks

## 1. Base

- [x] 1.1 Traer de `feature/create` `.gitignore`, pytest como dependencia de desarrollo, `errors.py` y `sandbox.py`, y verificar que `uv run pytest tests/test_sandbox.py` pasa
- [x] 1.2 Añadir `FolderNotFoundError` y hacer que `open_path` lo lance si falta un segmento (sin `create_missing`), con tests de "Rutas que no existen", y verificar que pasan

## 2. CLI

- [x] 2.1 Reescribir `cli.py` para descubrir los módulos de `prueba/commands/` y llamar a `handler(args, carpetas_dir)`, con tests en `tests/test_cli.py` que usen un comando falso (éxito, error a stderr sin traza, raíz no encontrada, ayuda y errores de uso en español, descubrimiento en orden alfabético), y verificar que pasan
- [x] 2.2 Documentar en `README.md` el uso general, los códigos de salida y cómo añadir un comando, crear `docs/comandos/`, y verificar que `uv run prueba --help` funciona como dice el README

## 3. Verificación

- [x] 3.1 Ejecutar `uv run pytest` completo y verificar que todos los tests pasan
