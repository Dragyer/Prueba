# Spec Delta

## Purpose

Define el comportamiento común de la línea de comandos `prueba`: cómo se invocan los comandos, en qué idioma habla al usuario y qué códigos de salida devuelve, para que todos los comandos del CRUD se comporten igual.

## ADDED Requirements

### Requirement: Comando prueba con subcomandos
La CLI SHALL llamarse `prueba` y ofrecer cada operación como un subcomando (`prueba <comando> ...`).

#### Scenario: Sin subcomando
- **WHEN** el usuario ejecuta `prueba` sin argumentos
- **THEN** el sistema muestra la ayuda general en la salida de error y termina con código 2

#### Scenario: Subcomando desconocido
- **WHEN** el usuario ejecuta `prueba desconocido`
- **THEN** el sistema muestra un error de uso en español y termina con código 2

### Requirement: Mensajes en español
Todos los textos que la CLI muestra al usuario (ayuda, confirmaciones y errores) SHALL estar en español, incluidos los textos fijos que genera la librería de argumentos.

#### Scenario: Ayuda general
- **WHEN** el usuario ejecuta `prueba --help`
- **THEN** la ayuda aparece en español, con la lista de comandos disponibles

#### Scenario: Falta un argumento
- **WHEN** el usuario ejecuta un subcomando sin un argumento obligatorio
- **THEN** el error de uso aparece en español y la CLI termina con código 2

### Requirement: Salida y códigos de salida
Si la operación tiene éxito, la CLI SHALL escribir la confirmación en la salida estándar y terminar con código 0. Si falla por un motivo previsto, SHALL escribir `Error: <mensaje>` en la salida de error, sin traza de Python, y terminar con código 1.

#### Scenario: Operación correcta
- **WHEN** un subcomando termina correctamente
- **THEN** su confirmación aparece en la salida estándar y la CLI termina con código 0

#### Scenario: Operación fallida
- **WHEN** un subcomando falla por un motivo previsto (ruta no válida, no existe, ya existe…)
- **THEN** aparece `Error: ` seguido del mensaje en español en la salida de error, sin traza, y la CLI termina con código 1
