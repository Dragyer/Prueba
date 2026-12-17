"""``prueba delete <ruta> [-r]``: delete a folder inside carpetas."""

import argparse
import errno
import os
import shutil
import stat
from pathlib import Path

from prueba import sandbox
from prueba.errors import (
    FolderManagerError,
    FolderNotFoundError,
    NotADirectoryInPathError,
    OperationFailedError,
    SymlinkNotAllowedError,
)


class FolderNotEmptyError(FolderManagerError):
    """The folder has contents and --recursive was not given."""

    def __init__(self, display_path: str) -> None:
        super().__init__(
            f"'{display_path}' no está vacía. "
            "Usa --recursive para borrarla con todo su contenido."
        )
        self.display_path = display_path


def delete_folder(base_dir: Path, user_path: str, recursive: bool = False) -> str:
    """Delete the folder ``user_path``; with ``recursive``, also its contents.

    Symbolic links inside the folder are removed as links and never
    followed. Returns the deleted path as shown to the user.
    """
    segments = sandbox.parse_user_path(user_path)
    *parent, name = segments
    shown = sandbox.display_path(segments)

    with sandbox.open_carpetas(base_dir) as carpetas_fd:
        with sandbox.open_path(carpetas_fd, tuple(parent)) as parent_fd:
            _check_is_real_folder(name, parent_fd, shown)
            if recursive:
                _remove_tree(name, parent_fd, tuple(parent))
            else:
                _remove_empty(name, parent_fd, shown)

    return shown


def register(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser(
        "delete",
        help="borra una carpeta",
        description=(
            "Borra una carpeta de carpetas. Sin --recursive solo borra carpetas vacías. "
            "Atención: con --recursive se borra todo su contenido y no se puede deshacer."
        ),
    )
    parser.add_argument("ruta", help="carpeta que se quiere borrar, relativa a carpetas")
    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="borra también todo el contenido de la carpeta (irreversible)",
    )
    parser.set_defaults(handler=_handle)


def _handle(args: argparse.Namespace, carpetas_dir: Path) -> str:
    shown = delete_folder(carpetas_dir, args.ruta, recursive=args.recursive)
    if args.recursive:
        return f"Carpeta borrada con todo su contenido: {shown}"
    return f"Carpeta borrada: {shown}"


def _check_is_real_folder(name: str, parent_fd: int, shown: str) -> None:
    try:
        mode = os.stat(name, dir_fd=parent_fd, follow_symlinks=False).st_mode
    except FileNotFoundError as error:
        raise FolderNotFoundError(shown) from error
    except OSError as error:
        raise OperationFailedError(shown, error) from error
    if stat.S_ISLNK(mode):
        raise SymlinkNotAllowedError(shown)
    if not stat.S_ISDIR(mode):
        raise NotADirectoryInPathError(shown)


def _remove_empty(name: str, parent_fd: int, shown: str) -> None:
    try:
        os.rmdir(name, dir_fd=parent_fd)
    except OSError as error:
        if error.errno in (errno.ENOTEMPTY, errno.EEXIST):
            raise FolderNotEmptyError(shown) from error
        if error.errno == errno.ENOENT:
            raise FolderNotFoundError(shown) from error
        if error.errno == errno.ENOTDIR:
            # Replaced by a link or a file after the check: never follow it.
            raise NotADirectoryInPathError(shown) from error
        raise OperationFailedError(shown, error) from error


def _remove_tree(name: str, parent_fd: int, parent_segments: tuple[str, ...]) -> None:
    if not shutil.rmtree.avoids_symlink_attacks:
        # Never expected on Linux; refuse instead of using the unsafe fallback.
        raise OperationFailedError(
            sandbox.display_path((*parent_segments, name)), OSError(errno.ENOTSUP, "")
        )

    def on_error(function, path, error):
        relative = Path(os.fsdecode(path)).parts
        shown = sandbox.display_path((*parent_segments, *relative))
        if isinstance(error, OSError) and error.errno == errno.ELOOP:
            raise SymlinkNotAllowedError(shown) from error
        if isinstance(error, OSError) and error.errno is not None:
            raise OperationFailedError(shown, error) from error
        # rmtree reports "Cannot call rmtree on a symbolic link" without errno.
        raise SymlinkNotAllowedError(shown) from error

    shutil.rmtree(name, dir_fd=parent_fd, onexc=on_error)
