"""CLI subcommands.

Each module in this package is one subcommand and must define
``register(subparsers)``, which adds its parser and sets ``handler`` with
``set_defaults``. The handler receives the parsed arguments and the
``carpetas`` directory and returns the confirmation message. It signals
failures by raising ``FolderManagerError``.

The CLI discovers the modules automatically, so adding a command never
requires editing a shared file.
"""
