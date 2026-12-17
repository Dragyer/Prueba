# delete

Borra una carpeta de `carpetas`.

```bash
uv run prueba delete [-r] <ruta>
```

`<ruta>` es relativa a `carpetas`. Sin `-r`, solo se borran carpetas vacías.

> **Atención:** con `-r` (o `--recursive`) se borra la carpeta con todo su contenido, y no se puede deshacer.

## Ejemplos

Borrar una carpeta vacía:

```bash
uv run prueba delete fotos/2024
```

```
Carpeta borrada: carpetas/fotos/2024
```

Borrar una carpeta con contenido:

```bash
uv run prueba delete -r fotos
```

```
Carpeta borrada con todo su contenido: carpetas/fotos
```

Los enlaces simbólicos que haya dentro se borran como enlaces: aquello a lo que apuntan no se toca.

## Errores

Todos terminan con código 1 sin borrar nada.

La carpeta tiene contenido y no se pasó `-r`:

```
Error: 'carpetas/fotos' no está vacía. Usa --recursive para borrarla con todo su contenido.
```

La carpeta no existe:

```
Error: 'carpetas/no-existe' no existe.
```

También falla si la ruta es un archivo, un enlace simbólico o pasa por uno, o si no es válida (`/`, `.`, rutas con `..`). El propio `carpetas` nunca se puede borrar.
