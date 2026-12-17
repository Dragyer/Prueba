# update

Renombra o mueve una carpeta dentro de `carpetas`, con todo su contenido.

```bash
uv run prueba update <origen> <destino>
```

Las dos rutas son relativas a `carpetas`.

- Si el destino está en la misma carpeta padre, solo cambia el nombre.
- Si está en otra carpeta, la carpeta se mueve.
- El destino no puede existir, y su carpeta padre sí. Nunca se sobrescribe nada, ni siquiera una carpeta vacía.

## Ejemplos

Cambiar el nombre:

```bash
uv run prueba update fotos/2024 fotos/viejas
```

```
Carpeta renombrada: carpetas/fotos/2024 -> carpetas/fotos/viejas
```

Mover a otra carpeta (`carpetas/archivo` tiene que existir):

```bash
uv run prueba update fotos/viejas archivo/viejas
```

```
Carpeta movida: carpetas/fotos/viejas -> carpetas/archivo/viejas
```

## Errores

Todos terminan con código 1 sin modificar nada.

El destino ya existe:

```
Error: 'carpetas/videos' ya existe.
```

La carpeta padre del destino no existe (créala antes con `prueba create`):

```
Error: 'carpetas/otro' no existe.
```

Mover una carpeta dentro de sí misma:

```
Error: No se puede mover 'carpetas/fotos' dentro de sí misma ('carpetas/fotos/2024/fotos').
```

También falla si el origen no existe, es un archivo o es un enlace simbólico, o si alguna ruta es absoluta, contiene `..` o pasa por un enlace simbólico.
