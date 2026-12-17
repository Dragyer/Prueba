# read

Muestra el contenido directo de una carpeta de `carpetas` (un solo nivel, como `ls`).

```bash
uv run prueba read [ruta]
```

`[ruta]` es relativa a `carpetas`. Si se omite, se lista la raíz de `carpetas`.

## Formato

- Primero las subcarpetas, terminadas en `/`; después el resto. Cada grupo va en orden alfabético.
- Los enlaces simbólicos se marcan con `@` y nunca se siguen.
- Se muestran también las entradas ocultas (las que empiezan por `.`).

## Ejemplos

```bash
uv run prueba read fotos
```

```
Contenido de carpetas/fotos:
  2024/
  notas.txt
```

```bash
uv run prueba read
```

```
Contenido de carpetas:
  fotos/
```

Si la carpeta está vacía:

```
carpetas/fotos/2024 está vacía.
```

## Errores

Termina con código 1 si la carpeta no existe, es un archivo, es un enlace simbólico o la ruta no es válida:

```bash
uv run prueba read no-existe
```

```
Error: 'carpetas/no-existe' no existe.
```
