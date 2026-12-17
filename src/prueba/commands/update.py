"""``prueba update <origen> <destino>``: rename or move a folder inside carpetas."""

import argparse
import ctypes
import errno
import os
import stat
from dataclasses import dataclass
from pathlib import Path

from prueba import sandbox
from prueba.errors import (
    AlreadyExistsError,
    FolderManagerError,
    FolderNotFoundError,
    NotADirectoryInPathError,
    OperationFailedError,
    SymlinkNotAllowedError,
)

RENAME_NOREPLACE = 1  # from <linux/fs.h>


class SameFolderError(FolderManagerError):
    """Origin and destination are the same folder."""

    def __init__(self, display_path: str) -> None:
        super().__init__(f"El origen y el destino son la misma carpeta ('{display_path}').")


class MoveIntoItselfError(FolderManagerError):
    """The destination is inside the origin folder."""

    def __init__(self, origin: str, destination: str) -> None:
        super().__init__(
            f"No se puede mover '{origin}' dentro de sí misma ('{destination}')."
        )


class RenameUnsupportedError(FolderManagerError):
    """The C library does not provide renameat2."""

    def __init__(self) -> None:
        super().__init__(
            "Este sistema no permite mover carpetas de forma segura "
            "(la biblioteca de C no tiene renameat2)."
        )


@dataclass(frozen=True)
class UpdateResult:
    origin: str
    destination: str
    moved: bool  # False when only the name changed (same parent folder)


def update_folder(base_dir: Path, origin: str, destination: str) -> UpdateResult:
    """Rename or move the folder ``origin`` to ``destination``, never overwriting."""
    src = sandbox.parse_user_path(origin)
    dst = sandbox.parse_user_path(destination)
    shown_src = sandbox.display_path(src)
    shown_dst = sandbox.display_path(dst)

    if src == dst:
        raise SameFolderError(shown_src)
    if dst[: len(src)] == src:
        raise MoveIntoItselfError(shown_src, shown_dst)

    *src_parent, src_name = src
    *dst_parent, dst_name = dst

    with sandbox.open_carpetas(base_dir) as carpetas_fd:
        with sandbox.open_path(carpetas_fd, tuple(src_parent)) as src_parent_fd:
            _check_is_real_folder(src_name, src_parent_fd, shown_src)
            with sandbox.open_path(carpetas_fd, tuple(dst_parent)) as dst_parent_fd:
                try:
                    rename_noreplace(src_parent_fd, src_name, dst_parent_fd, dst_name)
                except OSError as error:
                    raise _translate_rename_error(error, shown_src, shown_dst) from error

    return UpdateResult(shown_src, shown_dst, moved=src_parent != dst_parent)


def rename_noreplace(src_dir_fd: int, src_name: str, dst_dir_fd: int, dst_name: str) -> None:
    """Atomically rename, failing with EEXIST if the destination exists.

    Calls Linux's renameat2 with RENAME_NOREPLACE. Unlike os.rename, it never
    replaces an existing (even empty) directory.
    """
    renameat2 = _load_renameat2()
    result = renameat2(
        src_dir_fd, os.fsencode(src_name), dst_dir_fd, os.fsencode(dst_name), RENAME_NOREPLACE
    )
    if result != 0:
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code))


def register(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser(
        "update",
        help="renombra o mueve una carpeta",
        description=(
            "Renombra o mueve una carpeta dentro de carpetas, con todo su contenido. "
            "El destino no puede existir y su carpeta padre sí. Nunca sobrescribe nada."
        ),
    )
    parser.add_argument("origen", help="carpeta que se quiere renombrar o mover, relativa a carpetas")
    parser.add_argument(
        "destino",
        help="nueva ruta de la carpeta, relativa a carpetas (por ejemplo: archivo/2024)",
    )
    parser.set_defaults(handler=_handle)


def _handle(args: argparse.Namespace, carpetas_dir: Path) -> str:
    result = update_folder(carpetas_dir, args.origen, args.destino)
    verb = "movida" if result.moved else "renombrada"
    return f"Carpeta {verb}: {result.origin} -> {result.destination}"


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


def _translate_rename_error(error: OSError, shown_src: str, shown_dst: str) -> Exception:
    if error.errno == errno.EEXIST:
        return AlreadyExistsError(shown_dst)
    if error.errno == errno.ENOENT:
        return FolderNotFoundError(shown_src)
    if error.errno == errno.EINVAL:
        return MoveIntoItselfError(shown_src, shown_dst)
    return OperationFailedError(shown_src, error)


_renameat2 = None


def _load_renameat2():
    global _renameat2
    if _renameat2 is None:
        libc = ctypes.CDLL(None, use_errno=True)
        try:
            function = libc.renameat2
        except AttributeError as error:
            raise RenameUnsupportedError() from error
        function.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
        function.restype = ctypes.c_int
        _renameat2 = function
    return _renameat2
