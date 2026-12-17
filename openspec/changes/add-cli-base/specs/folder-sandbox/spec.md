# Spec Delta

## Purpose

Garantiza que todas las operaciones del gestor de carpetas actúen únicamente dentro del directorio `carpetas` de la raíz del proyecto, sin poder leer ni modificar nada fuera de él.

## ADDED Requirements

### Requirement: Ubicación del directorio carpetas
El sistema SHALL usar como directorio de trabajo `carpetas`, situado en la raíz del proyecto, sea cual sea el directorio desde el que se ejecute la CLI.

#### Scenario: Ejecución desde otro directorio
- **WHEN** el usuario ejecuta la CLI desde un directorio distinto de la raíz del proyecto
- **THEN** las operaciones actúan sobre `carpetas` en la raíz del proyecto y no sobre un `carpetas` del directorio actual

### Requirement: Creación automática del directorio carpetas
El sistema SHALL crear el directorio `carpetas` si no existe en el momento de ejecutar una operación que lo necesite.

#### Scenario: Primera ejecución
- **WHEN** el directorio `carpetas` no existe y el usuario ejecuta una operación válida
- **THEN** el sistema crea `carpetas` y realiza la operación dentro de él

#### Scenario: carpetas existe pero no es un directorio
- **WHEN** en la raíz del proyecto existe `carpetas` como archivo o como enlace simbólico
- **THEN** el sistema muestra un error en español, termina con código distinto de 0 y no modifica nada

### Requirement: Rutas relativas a carpetas
El sistema SHALL interpretar toda ruta que da el usuario como relativa a `carpetas`, con segmentos separados por `/`.

#### Scenario: Ruta de varios niveles
- **WHEN** el usuario indica la ruta `fotos/2024`
- **THEN** el sistema la interpreta como `carpetas/fotos/2024`

### Requirement: Rechazo de rutas no válidas
El sistema MUST rechazar, antes de tocar el disco, toda ruta vacía, absoluta o que contenga un segmento `..`, mostrando un error en español y terminando con código distinto de 0.

#### Scenario: Ruta absoluta
- **WHEN** el usuario indica la ruta `/tmp/x`
- **THEN** el sistema la rechaza y no crea ni modifica nada

#### Scenario: Ruta que intenta salir con ..
- **WHEN** el usuario indica la ruta `../fuera` o `fotos/../../fuera`
- **THEN** el sistema la rechaza y no crea ni modifica nada

#### Scenario: Ruta vacía
- **WHEN** el usuario indica una ruta vacía o formada solo por `/` o `.`
- **THEN** el sistema la rechaza y no crea ni modifica nada

### Requirement: Rechazo de enlaces simbólicos
El sistema MUST rechazar toda ruta en la que alguno de los elementos que ya existen dentro de `carpetas` sea un enlace simbólico, aunque el enlace apunte a otro lugar dentro de `carpetas`.

#### Scenario: Enlace simbólico hacia fuera
- **WHEN** existe `carpetas/atajo` como enlace simbólico a `/tmp` y el usuario indica la ruta `atajo/nueva`
- **THEN** el sistema la rechaza, muestra un error en español y no crea nada en `/tmp`

### Requirement: Rutas que no existen
Cuando una operación necesita que una ruta exista y alguno de sus elementos no existe, el sistema MUST fallar indicando en español el primer elemento que falta, sin crear nada.

#### Scenario: Falta una carpeta intermedia
- **WHEN** existe `carpetas/fotos` pero no `carpetas/fotos/2024` y una operación necesita `fotos/2024/verano`
- **THEN** el sistema muestra el error `'carpetas/fotos/2024' no existe.`, termina con código distinto de 0 y no crea nada
