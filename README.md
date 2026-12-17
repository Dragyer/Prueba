# prueba

Gestor de carpetas por línea de comandos. Solo funciona en Linux.

Todas las operaciones actúan dentro del directorio `carpetas/` de la raíz del proyecto, sea cual sea el directorio desde el que se ejecute el comando. Ninguna operación puede salir de ahí: se rechazan las rutas absolutas, las rutas con `..` y las que pasan por un enlace simbólico.

## Requisitos

- [uv](https://docs.astral.sh/uv/)
- Python 3.15 (uv lo instala si hace falta)

## Uso

### Crear una carpeta

```bash
uv run prueba create fotos
```

```
Carpeta creada: carpetas/fotos
```

Las carpetas intermedias que falten se crean también:

```bash
uv run prueba create fotos/2024/verano
```

```
Carpeta creada: carpetas/fotos/2024/verano
```

Si la carpeta ya existe, el comando avisa y no cambia nada:

```bash
uv run prueba create fotos
```

```
Error: 'carpetas/fotos' ya existe.
```

Para ver la ayuda: `uv run prueba --help` o `uv run prueba create --help`.

### Códigos de salida

| Código | Significado |
|---|---|
| 0 | La operación se hizo correctamente. |
| 1 | La operación falló (ruta no válida, la carpeta ya existe, enlace simbólico, permisos…). |
| 2 | Error de uso: falta un argumento o el comando no existe. |

## Tests

```bash
uv run pytest
```
