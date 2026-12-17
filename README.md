# prueba

Gestor de carpetas por línea de comandos. Solo funciona en Linux.

Todas las operaciones actúan dentro del directorio `carpetas/` de la raíz del proyecto, sea cual sea el directorio desde el que se ejecute el comando. Ninguna operación puede salir de ahí: se rechazan las rutas absolutas, las rutas con `..` y las que pasan por un enlace simbólico.

## Requisitos

- [uv](https://docs.astral.sh/uv/)
- Python 3.15 (uv lo instala si hace falta)

## Uso

```bash
uv run prueba --help            # lista los comandos disponibles
uv run prueba <comando> --help  # ayuda de un comando
```

Cada comando está documentado en [docs/comandos/](docs/comandos/).

### Códigos de salida

| Código | Significado |
|---|---|
| 0 | La operación se hizo correctamente. |
| 1 | La operación falló (ruta no válida, no existe, ya existe, enlace simbólico, permisos…). |
| 2 | Error de uso: falta un argumento o el comando no existe. |

## Desarrollo

Cada comando es un módulo de `src/prueba/commands/` que define `register(subparsers)`. La CLI los descubre sola, así que añadir un comando no obliga a tocar ningún archivo compartido. Ver la documentación de [src/prueba/commands/\_\_init\_\_.py](src/prueba/commands/__init__.py).

```bash
uv run pytest
```
