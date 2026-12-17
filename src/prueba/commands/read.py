"""``prueba read [ruta]``: list the direct contents of a folder inside carpetas."""

import argparse
import os
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from prueba import sandbox
from prueba.errors import OperationFailedError


class EntryKind(Enum):
    DIRECTORY = "directory"
    SYMLINK = "symlink"
    OTHER = "other"


@dataclass(frozen=True)
class Entry:
    name: str
    kind: EntryKind


@dataclass(frozen=True)
class FolderListing:
    shown_path: str
    entries: tuple[Entry, ...]


def list_folder(base_dir: Path, user_path: str | None = None) -> FolderListing:
    """List the direct contents of ``user_path`` (or of carpetas itself if None).

    Symbolic links are reported as such and never followed. Folders come
    first, then everything else; each group in alphabetical order.
    """
    segments = () if user_path is None else sandbox.parse_user_path(user_path)
    shown = sandbox.display_path(segments)

    with sandbox.open_carpetas(base_dir) as carpetas_fd:
        with sandbox.open_path(carpetas_fd, segments) as folder_fd:
            try:
                with os.scandir(folder_fd) as scanner:
                    entries = [Entry(entry.name, _kind_of(entry)) for entry in scanner]
            except OSError as error:
                raise OperationFailedError(shown, error) from error

    entries.sort(key=lambda entry: (entry.kind is not EntryKind.DIRECTORY, entry.name))
    return FolderListing(shown, tuple(entries))


def format_listing(listing: FolderListing) -> str:
    if not listing.entries:
        return f"{listing.shown_path} está vacía."
    lines = [f"Contenido de {listing.shown_path}:"]
    lines.extend(f"  {_format_entry(entry)}" for entry in listing.entries)
    return "\n".join(lines)


def register(subparsers: argparse._SubParsersAction) -> None:
    parser = subparsers.add_parser(
        "read",
        help="muestra el contenido de una carpeta",
        description=(
            "Muestra el contenido directo de una carpeta de carpetas: primero las "
            "subcarpetas (terminadas en /) y después el resto. Los enlaces simbólicos "
            "se marcan con @ y no se siguen."
        ),
    )
    parser.add_argument(
        "ruta",
        nargs="?",
        default=None,
        help="carpeta que se quiere ver, relativa a carpetas (si se omite, la raíz de carpetas)",
    )
    parser.set_defaults(handler=_handle)


def _handle(args: argparse.Namespace, carpetas_dir: Path) -> str:
    return format_listing(list_folder(carpetas_dir, args.ruta))


def _kind_of(entry: os.DirEntry) -> EntryKind:
    if entry.is_symlink():
        return EntryKind.SYMLINK
    if entry.is_dir(follow_symlinks=False):
        return EntryKind.DIRECTORY
    return EntryKind.OTHER


def _format_entry(entry: Entry) -> str:
    name = entry.name if entry.name.isprintable() else repr(entry.name)
    if entry.kind is EntryKind.DIRECTORY:
        return f"{name}/"
    if entry.kind is EntryKind.SYMLINK:
        return f"{name}@"
    return name
