# Spec Delta

## Purpose

Permite al usuario crear carpetas dentro de `carpetas` desde la línea de comandos, incluidas jerarquías de varios niveles, con mensajes en español y códigos de salida útiles para scripts.

## ADDED Requirements

### Requirement: Comando create
La CLI SHALL ofrecer el subcomando `create`, que recibe exactamente una ruta y crea esa carpeta dentro de `carpetas`, respetando las reglas de rutas de `folder-sandbox`.

#### Scenario: Crear una carpeta simple
- **WHEN** el usuario ejecuta `prueba create fotos` y `carpetas/fotos` no existe
- **THEN** el sistema crea `carpetas/fotos`, muestra un mensaje de confirmación en español con la ruta creada y termina con código 0

#### Scenario: Falta la ruta
- **WHEN** el usuario ejecuta `prueba create` sin ruta
- **THEN** el sistema muestra un error de uso en español y termina con código distinto de 0

### Requirement: Creación de carpetas intermedias
El comando `create` SHALL crear también todas las carpetas intermedias de la ruta que no existan.

#### Scenario: Ruta con intermedias inexistentes
- **WHEN** el usuario ejecuta `prueba create fotos/2024/verano` y `carpetas/fotos` no existe
- **THEN** el sistema crea `carpetas/fotos`, `carpetas/fotos/2024` y `carpetas/fotos/2024/verano` y termina con código 0

#### Scenario: Ruta con intermedias existentes
- **WHEN** `carpetas/fotos` ya existe y el usuario ejecuta `prueba create fotos/2024`
- **THEN** el sistema crea solo `carpetas/fotos/2024` y termina con código 0

### Requirement: Carpeta ya existente
El comando `create` MUST fallar sin modificar nada cuando la ruta final ya existe, sea carpeta o archivo.

#### Scenario: La carpeta ya existe
- **WHEN** `carpetas/fotos` ya existe y el usuario ejecuta `prueba create fotos`
- **THEN** el sistema muestra un error en español indicando que ya existe y termina con código distinto de 0

#### Scenario: Existe un archivo con ese nombre
- **WHEN** `carpetas/notas` es un archivo y el usuario ejecuta `prueba create notas`
- **THEN** el sistema muestra un error en español y termina con código distinto de 0 sin modificar el archivo

#### Scenario: Una intermedia es un archivo
- **WHEN** `carpetas/notas` es un archivo y el usuario ejecuta `prueba create notas/2024`
- **THEN** el sistema muestra un error en español y termina con código distinto de 0 sin crear nada

### Requirement: Mensajes en español
Todos los textos que la CLI muestra al usuario (ayuda, confirmaciones y errores) SHALL estar en español. Los errores se escriben en la salida de error y no muestran trazas de Python.

#### Scenario: Ayuda del comando
- **WHEN** el usuario ejecuta `prueba create --help`
- **THEN** el sistema muestra en español la descripción del comando y de su argumento

#### Scenario: Error sin traza
- **WHEN** el comando falla por cualquiera de los motivos previstos
- **THEN** el mensaje aparece en la salida de error, en español, sin traza de Python
