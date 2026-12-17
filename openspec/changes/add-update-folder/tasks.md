# Tasks

## 1. Lógica de update

- [x] 1.1 Implementar en `src/prueba/commands/update.py` el envoltorio de `renameat2` con `ctypes` (firma explícita, `RENAME_NOREPLACE`, traducción de errno a errores en español), con tests de éxito, de destino existente (también una carpeta vacía) y de origen inexistente, y verificar que pasan
- [x] 1.2 Implementar `update_folder(base_dir, origin, destination)`: comprobaciones de misma carpeta y de dentro de sí misma, apertura de los padres con `open_path`, comprobación de que el origen es una carpeta real y llamada al envoltorio, devolviendo si fue renombrado o movido. Tests en `tests/test_update.py` para todos los escenarios de "Origen válido", "Destino válido" y "Movimientos imposibles", comprobando que nada sale de `tmp_path`, y verificar que pasan

## 2. CLI y documentación

- [x] 2.1 Añadir `register(subparsers)` con `origen` y `destino` y ayuda en español, con tests de `cli.main(["update", ...])` (renombrar, mover, error con código 1, falta un argumento con código 2, `update --help` en español), y verificar que pasan y que `uv run prueba --help` lista `update`
- [x] 2.2 Documentar el comando en `docs/comandos/update.md` con ejemplos de renombrar, mover y los errores más comunes, y verificar que los ejemplos funcionan tal como están escritos

## 3. Verificación de integración

- [x] 3.1 Ejecutar `uv run pytest` completo y probar a mano desde `/tmp` renombrar y mover dentro de `carpetas`, `prueba update fotos ../fuera` y `prueba update fotos /tmp/x`, y verificar que las dos últimas fallan con código 1 sin mover nada
