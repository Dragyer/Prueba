"""``prueba create <ruta>``: create a folder (and missing parents) inside carpetas."""

import argparse
import os
from pathlib import Path

from prueba import sandbox
from prueba.errors import AlreadyExistsError, OperationFailedError, SymlinkNotAllowedError


def create_folder(base_dir: Path, user_path: str) -> str:
    """Create ``user_path`` inside ``base_dir`` (the ``carpetas`` directory).

    Missing intermediate folders are created too. The final folder must not
    exist yet. Returns the created path as shown to the user
    (``carpetas/...``).
    """
    segments = sandbox.parse_user_path(user_path)
    *parents, name = segments
    shown = sandbox.display_path(segments)

    with sandbox.open_carpetas(base_dir) as carpetas_fd:
        with sandbox.open_path(carpetas_fd, tuple(parents), create_missing=True) as parent_fd:
            try:
                os.mkdir(name, dir_fd=parent_fd)
            except FileExistsError as error:
                if sandbox.is_symlink_at(name, parent_fd):
                    raise SymlinkNotAllowedError(shown) from error
                raise AlreadyExistsError(shown) from error
            except OSError as error:
                raise OperationFailedError(shown, error) from error

    return shown


def register(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser(
        "create",
        help="crea una carpeta dentro de carpetas",
        description=(
            "Crea una carpeta dentro de carpetas. "
            "Las carpetas intermedias que falten también se crean."
        ),
    )
    parser.add_argument(
        "ruta",
        help="ruta de la carpeta, relativa a carpetas (por ejemplo: fotos/2024/verano)",
    )
    parser.set_defaults(handler=_handle)


def _handle(args: argparse.Namespace, carpetas_dir: Path) -> str:
    return f"Carpeta creada: {create_folder(carpetas_dir, args.ruta)}"
