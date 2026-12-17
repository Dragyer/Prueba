"""Exceptions raised by the folder manager.

Each exception carries the message shown to the user, in Spanish.
The CLI catches ``FolderManagerError`` and prints that message to stderr.
"""

import errno

# Spanish descriptions for the OS errors a user can realistically hit.
_ERRNO_MESSAGES = {
    errno.ENOENT: "no existe",
    errno.EACCES: "permiso denegado",
    errno.EPERM: "operación no permitida",
    errno.ENOSPC: "no queda espacio en el disco",
    errno.EROFS: "el sistema de archivos es de solo lectura",
    errno.ENAMETOOLONG: "el nombre es demasiado largo",
    errno.EDQUOT: "se superó la cuota de disco",
    errno.EMLINK: "se alcanzó el máximo de subcarpetas",
}


class FolderManagerError(Exception):
    """Base class for every expected folder manager failure."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class InvalidPathError(FolderManagerError):
    """The path given by the user is not allowed (absolute, '..', empty...)."""

    def __init__(self, user_path: str, reason: str) -> None:
        super().__init__(f"Ruta no válida '{user_path}': {reason}.")
        self.user_path = user_path
        self.reason = reason


class SymlinkNotAllowedError(FolderManagerError):
    """A component of the path is a symbolic link."""

    def __init__(self, display_path: str) -> None:
        super().__init__(
            f"'{display_path}' es un enlace simbólico; no se permiten enlaces simbólicos."
        )
        self.display_path = display_path


class AlreadyExistsError(FolderManagerError):
    """The final component of the path already exists."""

    def __init__(self, display_path: str) -> None:
        super().__init__(f"'{display_path}' ya existe.")
        self.display_path = display_path


class FolderNotFoundError(FolderManagerError):
    """A component of the path does not exist."""

    def __init__(self, display_path: str) -> None:
        super().__init__(f"'{display_path}' no existe.")
        self.display_path = display_path


class NotADirectoryInPathError(FolderManagerError):
    """A component of the path exists but is not a directory."""

    def __init__(self, display_path: str) -> None:
        super().__init__(f"'{display_path}' existe pero no es una carpeta.")
        self.display_path = display_path


class ProjectRootNotFoundError(FolderManagerError):
    """The project root (where 'carpetas' lives) could not be located."""

    def __init__(self, candidate: str) -> None:
        super().__init__(
            f"No se encontró la raíz del proyecto (se esperaba pyproject.toml en '{candidate}')."
        )
        self.candidate = candidate


class OperationFailedError(FolderManagerError):
    """An unexpected operating system error (permissions, disk full...)."""

    def __init__(self, display_path: str, os_error: OSError) -> None:
        detail = _ERRNO_MESSAGES.get(
            os_error.errno, f"error del sistema (errno {os_error.errno})"
        )
        super().__init__(f"No se pudo operar sobre '{display_path}': {detail}.")
        self.display_path = display_path
        self.os_error = os_error
