import re
import types

import pytest

from prueba import cli, sandbox
from prueba.errors import AlreadyExistsError

# Words that only appear if an argparse string was left untranslated.
ENGLISH_MARKERS = re.compile(
    r"\b(usage|options|positional arguments|show this help|required|invalid choice|error: argument)\b"
)


def _fake_command_module():
    """A stand-in for a module of prueba.commands."""

    def handler(args, carpetas_dir):
        if args.ruta == "falla":
            raise AlreadyExistsError("carpetas/falla")
        return f"Hecho: {args.ruta} en {carpetas_dir.name}"

    def register(subparsers):
        parser = subparsers.add_parser("prueba-cmd", help="comando de prueba")
        parser.add_argument("ruta", help="ruta de prueba")
        parser.set_defaults(handler=handler)

    return types.SimpleNamespace(register=register)


@pytest.fixture
def fake_command(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "find_project_root", lambda: tmp_path)
    monkeypatch.setattr(cli, "_command_modules", lambda: [_fake_command_module()])


def test_handler_message_is_printed_with_exit_ok(fake_command, capsys):
    assert cli.main(["prueba-cmd", "fotos"]) == cli.EXIT_OK
    out, err = capsys.readouterr()
    assert out == "Hecho: fotos en carpetas\n"
    assert err == ""


def test_folder_manager_error_goes_to_stderr_without_traceback(fake_command, capsys):
    assert cli.main(["prueba-cmd", "falla"]) == cli.EXIT_ERROR
    out, err = capsys.readouterr()
    assert out == ""
    assert err == "Error: 'carpetas/falla' ya existe.\n"
    assert "Traceback" not in err


def test_missing_project_root_is_reported(tmp_path, monkeypatch, capsys):
    fake_package = tmp_path / "src" / "prueba" / "__init__.py"
    fake_package.parent.mkdir(parents=True)
    fake_package.touch()
    real_find = sandbox.find_project_root
    monkeypatch.setattr(sandbox, "find_project_root", lambda: real_find(fake_package))
    monkeypatch.setattr(cli, "_command_modules", lambda: [_fake_command_module()])

    assert cli.main(["prueba-cmd", "fotos"]) == cli.EXIT_ERROR
    _, err = capsys.readouterr()
    assert "No se encontró la raíz del proyecto" in err


def test_help_is_in_spanish(fake_command, capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["--help"])
    assert excinfo.value.code == 0
    out, _ = capsys.readouterr()
    assert "uso: prueba" in out
    assert "muestra esta ayuda y termina" in out
    assert "prueba-cmd" in out
    assert not ENGLISH_MARKERS.search(out)


def test_missing_argument_is_usage_error_in_spanish(fake_command, capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["prueba-cmd"])
    assert excinfo.value.code == cli.EXIT_USAGE
    _, err = capsys.readouterr()
    assert "faltan los siguientes argumentos: ruta" in err
    assert not ENGLISH_MARKERS.search(err)


def test_unknown_command_is_usage_error_in_spanish(fake_command, capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["desconocido"])
    assert excinfo.value.code == cli.EXIT_USAGE
    _, err = capsys.readouterr()
    assert "opción no válida" in err
    assert not ENGLISH_MARKERS.search(err)


def test_no_command_shows_help(fake_command, capsys):
    assert cli.main([]) == cli.EXIT_USAGE
    _, err = capsys.readouterr()
    assert "uso: prueba" in err


def test_command_modules_are_discovered(tmp_path, monkeypatch):
    from prueba import commands

    (tmp_path / "zeta.py").write_text("def register(subparsers):\n    pass\n")
    (tmp_path / "alfa.py").write_text("def register(subparsers):\n    pass\n")
    monkeypatch.setattr(commands, "__path__", [str(tmp_path)])

    modules = cli._command_modules()

    assert [m.__name__ for m in modules] == ["prueba.commands.alfa", "prueba.commands.zeta"]
