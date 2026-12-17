# Tasks

## 1. Lógica de listado

- [ ] 1.1 Implementar `list_folder(base_dir, user_path)` en `src/prueba/commands/read.py` (raíz si no hay ruta, `os.scandir` sobre el descriptor, tipos sin seguir enlaces y orden carpetas → resto), con tests en `tests/test_read.py` para listar una carpeta, la raíz, un solo nivel, el orden y las marcas, el enlace no seguido, la carpeta que no existe, la ruta que es un archivo y la ruta que es un enlace, y verificar que pasan
- [ ] 1.2 Implementar `format_listing` (cabecera `Contenido de carpetas/...:`, sangría de dos espacios, `/` y `@`, mensaje de carpeta vacía, `repr` para nombres no imprimibles), con tests del formato, y verificar que pasan

## 2. CLI y documentación

- [ ] 2.1 Añadir `register(subparsers)` con `ruta` opcional y ayuda en español, con tests de `cli.main(["read", ...])` (éxito con código 0, carpeta que no existe con código 1 y su mensaje en la salida de error, `read --help` en español), y verificar que pasan y que `uv run prueba --help` lista `read`
- [ ] 2.2 Documentar el comando en `docs/comandos/read.md` con ejemplos de salida, y verificar que los ejemplos funcionan tal como están escritos

## 3. Verificación de integración

- [ ] 3.1 Ejecutar `uv run pytest` completo y probar a mano desde `/tmp` con `uv run --project /home/felipe/practica/prueba prueba read`, y verificar que lista el `carpetas` del proyecto y que `prueba read ../` falla con código 1
