# Tasks

## 1. Lógica de delete

- [ ] 1.1 Implementar `delete_folder(base_dir, user_path, recursive=False)` en `src/prueba/commands/delete.py` (abrir el padre, comprobar el objetivo con `stat` sin seguir enlaces, `rmdir` y `FolderNotEmptyError`), con tests en `tests/test_delete.py` para borrar una vacía, una con contenido sin `--recursive`, no existe, archivo, enlace e intento de borrar `carpetas`, y verificar que pasan
- [ ] 1.2 Añadir el modo recursivo con `shutil.rmtree(nombre, dir_fd=padre_fd)` y traducción de errores con `onexc`, con tests de borrado con contenido y de un enlace interno hacia una carpeta de fuera (que conserva sus archivos), y verificar que pasan

## 2. CLI y documentación

- [ ] 2.1 Añadir `register(subparsers)` con `ruta` y `-r/--recursive`, ayuda en español que advierta que el borrado recursivo es irreversible y los mensajes de confirmación de los dos modos, con tests de `cli.main(["delete", ...])` (éxito con código 0, carpeta con contenido con código 1, falta la ruta con código 2, `delete --help` en español), y verificar que pasan y que `uv run prueba --help` lista `delete`
- [ ] 2.2 Documentar el comando en `docs/comandos/delete.md` con ejemplos y la advertencia sobre `--recursive`, y verificar que los ejemplos funcionan tal como están escritos

## 3. Verificación de integración

- [ ] 3.1 Ejecutar `uv run pytest` completo y probar a mano desde `/tmp`: borrar una vacía, una con contenido con `-r`, una con un enlace hacia `/tmp/prueba-externa` (que debe conservar su contenido), y `prueba delete ../x`, `prueba delete /` y `prueba delete .`, y verificar que estos tres últimos fallan con código 1 sin borrar nada
