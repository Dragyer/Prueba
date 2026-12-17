"""Command line interface. All user-facing text is in Spanish."""

import argparse
import importlib
import pkgutil
import sys
from collections.abc import Sequence
from pathlib import Path

from prueba import commands, sandbox
from prueba.errors import FolderManagerError

EXIT_OK = 0
EXIT_ERROR = 1
EXIT_USAGE = 2

# Spanish versions of argparse's built-in strings. argparse looks them up
# through its module-level ``_`` (gettext) function at call time, so replacing
# that function translates them. Unknown strings are left untouched.
_ARGPARSE_TRANSLATIONS = {
    "usage: ": "uso: ",
    "positional arguments": "argumentos posicionales",
    "options": "opciones",
    "subcommands": "subcomandos",
    "show this help message and exit": "muestra esta ayuda y termina",
    "%(prog)s: error: %(message)s\n": "%(prog)s: error: %(message)s\n",
    "%(prog)s: warning: %(message)s\n": "%(prog)s: aviso: %(message)s\n",
    "argument %(argument_name)s: %(message)s": "argumento %(argument_name)s: %(message)s",
    "the following arguments are required: %s": "faltan los siguientes argumentos: %s",
    "unrecognized arguments: %s": "argumentos no reconocidos: %s",
    "invalid choice: %(value)r (choose from %(choices)s)":
        "opción no válida: %(value)r (elige entre %(choices)s)",
    "invalid choice: %(value)r, maybe you meant %(closest)r? (choose from %(choices)s)":
        "opción no válida: %(value)r, ¿quisiste decir %(closest)r? (elige entre %(choices)s)",
    "expected one argument": "se esperaba un argumento",
    "ambiguous option: %(option)s could match %(matches)s":
        "opción ambigua: %(option)s puede ser %(matches)s",
    "unexpected option string: %s": "opción inesperada: %s",
}


def _translate(message: str) -> str:
    return _ARGPARSE_TRANSLATIONS.get(message, message)


argparse._ = _translate


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="prueba",
        description="Gestor de carpetas. Todas las operaciones actúan dentro del directorio carpetas.",
    )
    subparsers = parser.add_subparsers(dest="command", title="comandos", metavar="<comando>")
    for module in _command_modules():
        module.register(subparsers)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help(sys.stderr)
        return EXIT_USAGE

    try:
        message = args.handler(args, _carpetas_dir())
    except FolderManagerError as error:
        print(f"Error: {error.message}", file=sys.stderr)
        return EXIT_ERROR

    print(message)
    return EXIT_OK


def _command_modules():
    """Every module of ``prueba.commands``, in alphabetical order."""
    names = sorted(info.name for info in pkgutil.iter_modules(commands.__path__))
    return [importlib.import_module(f"{commands.__name__}.{name}") for name in names]


def _carpetas_dir() -> Path:
    return sandbox.carpetas_path(sandbox.find_project_root())
