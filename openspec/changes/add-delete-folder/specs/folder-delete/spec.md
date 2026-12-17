# Spec Delta

## Purpose

Permite al usuario borrar carpetas de `carpetas` desde la CLI, solo vacías por defecto y con su contenido cuando lo pide de forma explícita, sin poder borrar nunca nada fuera de `carpetas`.

## ADDED Requirements

### Requirement: Comando delete
La CLI SHALL ofrecer el subcomando `delete`, que recibe una ruta relativa a `carpetas`, sujeta a las reglas de `folder-sandbox`, y borra esa carpeta si está vacía.

#### Scenario: Borrar una carpeta vacía
- **WHEN** `carpetas/fotos/2024` existe y está vacía, y el usuario ejecuta `prueba delete fotos/2024`
- **THEN** el sistema borra `carpetas/fotos/2024`, deja `carpetas/fotos`, muestra `Carpeta borrada: carpetas/fotos/2024` y termina con código 0

#### Scenario: Falta la ruta
- **WHEN** el usuario ejecuta `prueba delete` sin ruta
- **THEN** el sistema muestra un error de uso en español y termina con código 2

### Requirement: Carpetas con contenido
Sin `--recursive`, el comando MUST fallar sin borrar nada si la carpeta tiene contenido. Con `--recursive` (o `-r`), SHALL borrar la carpeta y todo su contenido.

#### Scenario: Carpeta con contenido sin --recursive
- **WHEN** `carpetas/fotos` contiene `notas.txt` y el usuario ejecuta `prueba delete fotos`
- **THEN** el sistema muestra un error en español indicando que la carpeta no está vacía y que se puede usar `--recursive`, termina con código 1 y no borra nada

#### Scenario: Carpeta con contenido con --recursive
- **WHEN** `carpetas/fotos` contiene subcarpetas y archivos y el usuario ejecuta `prueba delete --recursive fotos`
- **THEN** el sistema borra `carpetas/fotos` con todo su contenido, muestra `Carpeta borrada con todo su contenido: carpetas/fotos` y termina con código 0

### Requirement: Enlaces simbólicos al borrar con contenido
Al borrar con `--recursive`, los enlaces simbólicos que haya dentro de la carpeta SHALL borrarse como enlaces, sin seguirlos y sin tocar aquello a lo que apuntan.

#### Scenario: Enlace interno hacia fuera
- **WHEN** `carpetas/fotos/atajo` es un enlace simbólico a una carpeta de fuera de `carpetas` con archivos, y el usuario ejecuta `prueba delete -r fotos`
- **THEN** el sistema borra `carpetas/fotos` y el enlace, y la carpeta de fuera conserva todos sus archivos

### Requirement: Rutas que no se pueden borrar
El comando MUST fallar sin borrar nada cuando la ruta no existe, es un archivo o es un enlace simbólico (o pasa por uno). Nunca borra el propio `carpetas`.

#### Scenario: La carpeta no existe
- **WHEN** el usuario ejecuta `prueba delete no-existe`
- **THEN** el sistema muestra `Error: 'carpetas/no-existe' no existe.` y termina con código 1

#### Scenario: La ruta es un archivo
- **WHEN** `carpetas/notas.txt` es un archivo y el usuario ejecuta `prueba delete notas.txt`
- **THEN** el sistema muestra un error en español indicando que no es una carpeta, termina con código 1 y no borra el archivo

#### Scenario: La ruta es un enlace simbólico
- **WHEN** `carpetas/atajo` es un enlace simbólico a una carpeta y el usuario ejecuta `prueba delete -r atajo`
- **THEN** el sistema muestra un error en español sobre el enlace simbólico, termina con código 1 y no borra ni el enlace ni su destino

#### Scenario: Intentar borrar carpetas
- **WHEN** el usuario ejecuta `prueba delete .` o `prueba delete /`
- **THEN** el sistema rechaza la ruta con un error en español, termina con código 1 y `carpetas` sigue existiendo
