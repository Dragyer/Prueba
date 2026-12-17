"""Confinement of every operation to the ``carpetas`` directory.

Paths given by the user are validated as plain text first (``parse_user_path``)
and then walked on disk one segment at a time through directory file
descriptors opened with ``O_NOFOLLOW``. That way no symbolic link is ever
followed and nothing outside ``carpetas`` can be reached, even if the file
system changes while the command runs. Linux only.
"""

import errno
import os
import stat
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from prueba.errors import (
    FolderNotFoundError,
    InvalidPathError,
    NotADirectoryInPathError,
    OperationFailedError,
    ProjectRootNotFoundError,
    SymlinkNotAllowedError,
)

CARPETAS_DIR_NAME = "carpetas"

_DIR_OPEN_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC


def parse_user_path(user_path: str) -> tuple[str, ...]:
    """Turn a user path relative to ``carpetas`` into its segments.

    Empty and ``.`` segments are dropped. Absolute paths, ``..`` segments,
    NUL characters and paths with no segment left are rejected.
    """
    if "\0" in user_path:
        raise InvalidPathError(user_path, "contiene un carácter nulo")
    if user_path.startswith("/"):
        raise InvalidPathError(
            user_path, "las rutas absolutas no están permitidas, usa una ruta relativa a carpetas"
        )
    segments = tuple(part for part in user_path.split("/") if part not in ("", "."))
    if ".." in segments:
        raise InvalidPathError(user_path, "no se permite '..'")
    if not segments:
        raise InvalidPathError(user_path, "la ruta está vacía")
    return segments


def display_path(segments: tuple[str, ...]) -> str:
    """Path shown to the user, always starting with ``carpetas``."""
    return "/".join((CARPETAS_DIR_NAME, *segments))


def find_project_root(package_file: str | Path = __file__) -> Path:
    """Return the project root: two levels above the ``prueba`` package.

    The layout is ``<root>/src/prueba/``. A ``pyproject.toml`` must exist
    there; otherwise ``carpetas`` would end up in an unexpected place.
    """
    root = Path(package_file).resolve().parents[2]
    if not (root / "pyproject.toml").is_file():
        raise ProjectRootNotFoundError(str(root))
    return root


def carpetas_path(project_root: Path) -> Path:
    """Location of the ``carpetas`` directory for a given project root."""
    return project_root / CARPETAS_DIR_NAME


@contextmanager
def open_carpetas(base_dir: Path) -> Iterator[int]:
    """Open ``base_dir`` (the ``carpetas`` directory), creating it if missing.

    Yields a directory file descriptor that is closed on exit. ``base_dir``
    itself must be a real directory, not a symbolic link or a file.
    """
    try:
        os.mkdir(base_dir)
    except FileExistsError:
        pass
    except OSError as error:
        raise OperationFailedError(CARPETAS_DIR_NAME, error) from error

    fd = _open_dir(str(base_dir), dir_fd=None, shown=CARPETAS_DIR_NAME)
    try:
        yield fd
    finally:
        os.close(fd)


@contextmanager
def open_path(
    carpetas_fd: int, segments: tuple[str, ...], *, create_missing: bool = False
) -> Iterator[int]:
    """Walk ``segments`` below ``carpetas_fd`` and yield the final directory fd.

    Every segment is opened relative to the previous one with ``O_NOFOLLOW``.
    With ``create_missing``, segments that do not exist are created on the way;
    otherwise a missing segment raises ``FolderNotFoundError``.
    The yielded descriptor (and every intermediate one) is closed on exit;
    ``carpetas_fd`` is left open for the caller.
    """
    current = carpetas_fd
    try:
        for index, segment in enumerate(segments):
            shown = display_path(segments[: index + 1])
            if create_missing:
                _mkdir_if_missing(segment, current, shown)
            next_fd = _open_dir(segment, dir_fd=current, shown=shown)
            if current != carpetas_fd:
                os.close(current)
            current = next_fd
        yield current
    finally:
        if current != carpetas_fd:
            os.close(current)


def is_symlink_at(name: str, dir_fd: int | None) -> bool:
    """Whether ``name`` inside ``dir_fd`` is a symbolic link (without following it)."""
    try:
        return stat.S_ISLNK(os.stat(name, dir_fd=dir_fd, follow_symlinks=False).st_mode)
    except OSError:
        return False


def _mkdir_if_missing(name: str, dir_fd: int, shown: str) -> None:
    try:
        os.mkdir(name, dir_fd=dir_fd)
    except FileExistsError:
        pass  # Already there; _open_dir checks that it is a real directory.
    except OSError as error:
        raise OperationFailedError(shown, error) from error


def _open_dir(name: str, *, dir_fd: int | None, shown: str) -> int:
    """Open a directory without following symbolic links, translating errors."""
    try:
        return os.open(name, _DIR_OPEN_FLAGS, dir_fd=dir_fd)
    except OSError as error:
        if error.errno == errno.ELOOP or (
            error.errno == errno.ENOTDIR and is_symlink_at(name, dir_fd)
        ):
            raise SymlinkNotAllowedError(shown) from error
        if error.errno == errno.ENOTDIR:
            raise NotADirectoryInPathError(shown) from error
        if error.errno == errno.ENOENT and dir_fd is not None:
            raise FolderNotFoundError(shown) from error
        raise OperationFailedError(shown, error) from error

