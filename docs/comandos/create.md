# create

Crea una carpeta dentro de `carpetas`.

```bash
uv run prueba create <ruta>
```

`<ruta>` es relativa a `carpetas` y puede tener varios niveles.

## Ejemplos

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

## Errores

Si la carpeta ya existe, el comando avisa, no cambia nada y termina con código 1:

```bash
uv run prueba create fotos
```

```
Error: 'carpetas/fotos' ya existe.
```

También falla con código 1 si la ruta es absoluta, contiene `..`, pasa por un enlace simbólico o alguna carpeta intermedia es un archivo.
