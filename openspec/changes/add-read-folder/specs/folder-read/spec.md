# Spec Delta

## Purpose

Permite al usuario ver desde la CLI qué contiene una carpeta de `carpetas` (subcarpetas, archivos y enlaces simbólicos), un nivel cada vez y sin salir nunca de `carpetas`.

## ADDED Requirements

### Requirement: Comando read
La CLI SHALL ofrecer el subcomando `read`, que recibe una ruta opcional relativa a `carpetas` y lista el contenido directo de esa carpeta, respetando las reglas de `folder-sandbox`. Sin ruta, lista la raíz de `carpetas`.

#### Scenario: Listar una carpeta
- **WHEN** `carpetas/fotos` contiene la carpeta `2024` y el archivo `notas.txt`, y el usuario ejecuta `prueba read fotos`
- **THEN** el sistema muestra la cabecera `Contenido de carpetas/fotos:` seguida de `2024/` y `notas.txt`, uno por línea, y termina con código 0

#### Scenario: Listar la raíz
- **WHEN** el usuario ejecuta `prueba read` sin ruta
- **THEN** el sistema lista el contenido de `carpetas` con la cabecera `Contenido de carpetas:` y termina con código 0

#### Scenario: Solo un nivel
- **WHEN** existe `carpetas/fotos/2024/verano` y el usuario ejecuta `prueba read fotos`
- **THEN** el listado muestra `2024/`, pero no `verano`

### Requirement: Formato de las entradas
Cada entrada SHALL aparecer en una línea, con dos espacios de sangría. Las carpetas van primero, terminadas en `/`, y después el resto de entradas. Dentro de cada grupo, el orden es alfabético. Los enlaces simbólicos se muestran como `nombre@` y no se siguen. Se incluyen las entradas ocultas (las que empiezan por `.`).

#### Scenario: Orden y marcas
- **WHEN** una carpeta contiene `b.txt`, la carpeta `zeta`, la carpeta `alfa`, el archivo oculto `.oculto` y el enlace `atajo`
- **THEN** el listado es `alfa/`, `zeta/`, `.oculto`, `atajo@`, `b.txt`

#### Scenario: El enlace no se sigue
- **WHEN** `carpetas/fotos/atajo` es un enlace simbólico a `/tmp` y el usuario ejecuta `prueba read fotos`
- **THEN** el listado muestra `atajo@` y no muestra nada del contenido de `/tmp`

### Requirement: Carpeta vacía
Si la carpeta no tiene contenido, el comando SHALL indicarlo con un mensaje en español y terminar con código 0.

#### Scenario: Carpeta sin contenido
- **WHEN** `carpetas/vacia` existe y está vacía y el usuario ejecuta `prueba read vacia`
- **THEN** el sistema muestra `carpetas/vacia está vacía.` y termina con código 0

### Requirement: Ruta que no se puede listar
El comando MUST fallar sin mostrar ningún listado cuando la ruta no existe, es un archivo o pasa por un enlace simbólico.

#### Scenario: La carpeta no existe
- **WHEN** el usuario ejecuta `prueba read no-existe`
- **THEN** el sistema muestra `Error: 'carpetas/no-existe' no existe.` y termina con código 1

#### Scenario: La ruta es un archivo
- **WHEN** `carpetas/notas.txt` es un archivo y el usuario ejecuta `prueba read notas.txt`
- **THEN** el sistema muestra un error en español indicando que no es una carpeta y termina con código 1

#### Scenario: La ruta es un enlace simbólico
- **WHEN** `carpetas/atajo` es un enlace simbólico y el usuario ejecuta `prueba read atajo`
- **THEN** el sistema muestra un error en español sobre el enlace simbólico y termina con código 1
