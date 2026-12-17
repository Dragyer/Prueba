"""Folder operations. They raise ``FolderManagerError`` and never print."""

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
