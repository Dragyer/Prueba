# Design

## Context

> Nota: después de implementarlo, el confinamiento, la CLI y los errores se movieron a `dev` (cambio `add-cli-base`). El comando quedó en `src/prueba/commands/create.py`, con `create_folder` y `register`. El resto de este diseño sigue siendo válido.

El paquete `src/prueba/` solo contiene un `__init__.py` vacío, y `pyproject.toml` ya declara el comando `prueba = "prueba:main"`. El proyecto usa uv, que instala el propio proyecto en modo editable dentro de `.venv`, y exige Python 3.15. Solo hay que soportar Linux.

Este es el primer cambio del CRUD: lo que se decida aquí sobre la CLI, el confinamiento a `carpetas` y el manejo de errores lo heredarán borrar, renombrar y listar. Ver `proposal.md` y las specs `folder-sandbox` y `folder-create` para el comportamiento exigido.

## Goals / Non-Goals

**Goals:**
- Que sea imposible, y no solo improbable, crear algo fuera de `carpetas`, incluso si alguien cambia un enlace simbólico mientras el comando se ejecuta.
- Separar la lógica (validar rutas, crear carpetas) de la CLI, para que los siguientes comandos reutilicen la primera y se pueda probar sin lanzar procesos.
- No añadir dependencias de ejecución.

**Non-Goals:**
- Configurar la ubicación de `carpetas` por variable de entorno o por opción de la CLI.
- Permisos personalizados de las carpetas creadas: se usan los que dé la `umask` del usuario.
- Traducir la CLI a otros idiomas: los textos en español se escriben directamente.

## Decisions

### 1. CLI con `argparse` de la biblioteca estándar
Se usa `argparse` con subcomandos (`add_subparsers`), así `create` convive después con `delete`, `rename` y `list`.

- Alternativas: `click` o `typer`. Darían una CLI algo más cómoda, pero añaden una dependencia y tampoco vienen en español.
- Coste: `argparse` genera en inglés sus textos fijos ("usage:", "options", "the following arguments are required"…). Esos textos pasan por la función `gettext` del módulo, así que se sustituye `argparse._` por una función que traduce esas cadenas concretas al español con un diccionario. Los textos propios (descripciones, ayudas de argumentos) se escriben directamente en español.

### 2. Ubicación de `carpetas`: derivada del paquete
La raíz del proyecto se calcula como `Path(__file__).resolve().parents[2]` (de `src/prueba/` a la raíz), y `carpetas` cuelga de ahí. Antes de usarla se comprueba que en esa raíz existe `pyproject.toml`. Si no existe, el comando termina con un error en español en lugar de crear `carpetas` en un lugar inesperado.

- Alternativa: usar el directorio actual. Descartada porque el usuario pidió que `carpetas` esté siempre en la raíz del proyecto.
- Funciona porque uv instala el proyecto en modo editable. Una instalación no editable (por ejemplo, un wheel) haría fallar esa comprobación de forma controlada.
- Para los tests, las funciones de la lógica reciben el directorio base como parámetro. Solo la CLI calcula la ruta real.

### 3. Recorrer la ruta con descriptores de directorio y `O_NOFOLLOW`
En vez de unir rutas y llamar a `os.makedirs`, se abre `carpetas` con `os.open(..., O_RDONLY | O_DIRECTORY | O_NOFOLLOW)`. Después se recorre la ruta segmento a segmento:

- si el segmento existe, se abre relativo al descriptor anterior (`dir_fd=`) con `O_DIRECTORY | O_NOFOLLOW`;
- si no existe, se crea con `os.mkdir(nombre, dir_fd=fd)` y luego se abre igual.

Con `O_NOFOLLOW`, abrir un enlace simbólico falla (`ELOOP`), y si el segmento es un archivo, `O_DIRECTORY` falla (`ENOTDIR`). Si la carpeta final ya existe, `os.mkdir` falla de forma atómica con `FileExistsError`. Todos los descriptores se cierran en un `finally`.

- Alternativa: validar con `Path.resolve()` y comprobar que la ruta queda dentro de `carpetas`, y crear después con `makedirs`. Es más simple, pero deja una ventana de carrera entre la comprobación y la creación, y aceptaría enlaces que apuntan dentro de `carpetas`, que la spec prohíbe.
- `dir_fd` y `O_NOFOLLOW` funcionan en Linux, que es la única plataforma soportada.

### 4. Validación de la ruta antes de tocar el disco
Una función pura convierte el texto del usuario en una lista de segmentos:

- rechaza las rutas absolutas (que empiezan por `/`) y las que contienen el carácter NUL;
- descarta los segmentos vacíos y los `.` (`fotos//2024/.` equivale a `fotos/2024`);
- rechaza cualquier segmento `..`, aunque no llegue a salir de `carpetas`, por simplicidad y para seguir la spec;
- rechaza la ruta si no queda ningún segmento.

La comprobación de enlaces simbólicos no puede hacerse sin mirar el disco, así que queda en el paso del punto 3.

### 5. Módulos
- `prueba/__init__.py`: expone `main` (lo exige `pyproject.toml`) y delega en `cli`.
- `prueba/cli.py`: construye el parser, la traducción de `argparse`, la salida por pantalla y los códigos de salida.
- `prueba/sandbox.py`: localización de `carpetas`, validación de rutas y recorrido seguro con descriptores. Lo reutilizarán los siguientes comandos.
- `prueba/operations.py`: `create_folder(base_dir, user_path)`, que devuelve la ruta creada relativa a `carpetas`.
- `prueba/errors.py`: jerarquía de excepciones (`FolderManagerError` como base; `InvalidPathError`, `SymlinkNotAllowedError`, `AlreadyExistsError`, `NotADirectoryInPathError`, `ProjectRootNotFoundError`) que llevan el mensaje en español.

La lógica solo lanza estas excepciones y nunca imprime. La CLI las captura, escribe el mensaje en la salida de error y termina con código 1. Así no se muestran trazas de Python.

### 6. Salida y códigos de salida
- Éxito: `Carpeta creada: carpetas/fotos/2024` en la salida estándar, código 0.
- Error de la operación: mensaje en la salida de error, código 1.
- Error de uso (falta un argumento, subcomando desconocido): lo gestiona `argparse`, que termina con código 2.
- Sin subcomando: se muestra la ayuda y se termina con código 2.

### 7. Tests con pytest
`pytest` se añade como dependencia de desarrollo (`uv add --dev pytest`). Los tests de `sandbox` y `operations` usan `tmp_path` como directorio base. Unos pocos tests de la CLI llaman a `cli.main(argv)` sustituyendo la raíz del proyecto por `tmp_path` con `monkeypatch`, y comprueban la salida con `capsys`. El `carpetas` real nunca se toca en los tests.

## Risks / Trade-offs

- [La traducción de `argparse` depende de cadenas internas que pueden cambiar entre versiones de Python] → Si una cadena cambia, ese texto aparece en inglés pero el comando sigue funcionando. Un test de la ayuda y del error de uso lo detecta.
- [Si el proyecto se instala de forma no editable, `parents[2]` no apunta a la raíz] → Se comprueba `pyproject.toml` y se falla con un mensaje claro. Es un caso que no se espera, porque el proyecto se usa con `uv run`.
- [Si falla a mitad de una creación con intermedias (por ejemplo, por permisos), las carpetas ya creadas se quedan] → Es aceptable y es lo mismo que hace `mkdir -p`. El mensaje de error indica en qué segmento falló.
- [Un `carpetas` existente que sea un enlace simbólico se rechaza siempre] → Es lo que pide la spec. Si el usuario quiere `carpetas` en otro disco, eso queda fuera de este cambio.

## Migration Plan

No aplica: no hay versión anterior ni datos existentes. Para deshacer el cambio basta con revertir el código y borrar el directorio `carpetas/`.
