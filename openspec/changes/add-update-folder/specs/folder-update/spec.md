# Spec Delta

## Purpose

Permite al usuario cambiar el nombre de una carpeta o moverla a otra ubicación dentro de `carpetas` desde la CLI, sin sobrescribir nada y sin poder sacar ninguna carpeta de `carpetas`.

## ADDED Requirements

### Requirement: Comando update
La CLI SHALL ofrecer el subcomando `update`, que recibe una ruta de origen y una de destino, ambas relativas a `carpetas` y sujetas a las reglas de `folder-sandbox`, y deja la carpeta de origen, con todo su contenido, en la ruta de destino.

#### Scenario: Cambiar el nombre
- **WHEN** existe `carpetas/fotos/2024` y el usuario ejecuta `prueba update fotos/2024 fotos/viejas`
- **THEN** la carpeta pasa a ser `carpetas/fotos/viejas` con el mismo contenido, el sistema muestra `Carpeta renombrada: carpetas/fotos/2024 -> carpetas/fotos/viejas` y termina con código 0

#### Scenario: Mover a otra carpeta
- **WHEN** existen `carpetas/fotos/2024` y `carpetas/archivo`, y el usuario ejecuta `prueba update fotos/2024 archivo/2024`
- **THEN** la carpeta pasa a ser `carpetas/archivo/2024` con todo su contenido, el sistema muestra `Carpeta movida: carpetas/fotos/2024 -> carpetas/archivo/2024` y termina con código 0

#### Scenario: Faltan argumentos
- **WHEN** el usuario ejecuta `prueba update fotos` sin destino
- **THEN** el sistema muestra un error de uso en español y termina con código 2

### Requirement: Origen válido
El origen MUST ser una carpeta que exista. Si no existe, es un archivo o es un enlace simbólico (o pasa por uno), el comando falla sin modificar nada.

#### Scenario: El origen no existe
- **WHEN** el usuario ejecuta `prueba update no-existe otra`
- **THEN** el sistema muestra `Error: 'carpetas/no-existe' no existe.` y termina con código 1

#### Scenario: El origen es un archivo
- **WHEN** `carpetas/notas.txt` es un archivo y el usuario ejecuta `prueba update notas.txt otras.txt`
- **THEN** el sistema muestra un error en español indicando que no es una carpeta y termina con código 1 sin renombrar el archivo

#### Scenario: El origen es un enlace simbólico
- **WHEN** `carpetas/atajo` es un enlace simbólico y el usuario ejecuta `prueba update atajo otro`
- **THEN** el sistema muestra un error en español sobre el enlace simbólico y termina con código 1

### Requirement: Destino válido
La carpeta padre del destino MUST existir y ser una carpeta real, y el destino MUST NOT existir. El comando nunca sobrescribe nada, ni siquiera una carpeta vacía.

#### Scenario: El destino ya existe
- **WHEN** existen `carpetas/fotos` y `carpetas/videos` (vacía), y el usuario ejecuta `prueba update fotos videos`
- **THEN** el sistema muestra `Error: 'carpetas/videos' ya existe.`, termina con código 1, y las dos carpetas quedan como estaban

#### Scenario: La carpeta padre del destino no existe
- **WHEN** no existe `carpetas/archivo` y el usuario ejecuta `prueba update fotos archivo/fotos`
- **THEN** el sistema muestra `Error: 'carpetas/archivo' no existe.` y termina con código 1 sin crear nada

#### Scenario: El destino pasa por un enlace simbólico
- **WHEN** `carpetas/atajo` es un enlace simbólico a `/tmp` y el usuario ejecuta `prueba update fotos atajo/fotos`
- **THEN** el sistema muestra un error en español sobre el enlace simbólico, termina con código 1 y no mueve nada a `/tmp`

### Requirement: Movimientos imposibles
El comando MUST rechazar mover una carpeta dentro de sí misma o de una de sus subcarpetas, y que el origen y el destino sean la misma carpeta.

#### Scenario: Mover dentro de sí misma
- **WHEN** existe `carpetas/fotos/2024` y el usuario ejecuta `prueba update fotos fotos/2024/fotos`
- **THEN** el sistema muestra un error en español indicando que no se puede mover una carpeta dentro de sí misma y termina con código 1

#### Scenario: Origen y destino iguales
- **WHEN** el usuario ejecuta `prueba update fotos fotos/`
- **THEN** el sistema muestra un error en español indicando que el origen y el destino son la misma carpeta y termina con código 1
