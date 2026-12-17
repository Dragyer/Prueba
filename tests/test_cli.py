import re

import pytest

from prueba import cli, sandbox

# Words that only appear if an argparse string was left untranslated.
ENGLISH_MARKERS = re.compile(
    r"\b(usage|options|positional arguments|show this help|required|invalid choice|error: argument)\b"
)


@pytest.fixture
def project_root(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "find_project_root", lambda: tmp_path)
    return tmp_path


def test_create_prints_confirmation(project_root, capsys):
    assert cli.main(["create", "fotos/2024"]) == cli.EXIT_OK
    out, err = capsys.readouterr()
    assert out == "Carpeta creada: carpetas/fotos/2024\n"
    assert err == ""
    assert (project_root / "carpetas" / "fotos" / "2024").is_dir()


def test_existing_folder_exits_with_error(project_root, capsys):
    (project_root / "carpetas" / "fotos").mkdir(parents=True)
    assert cli.main(["create", "fotos"]) == cli.EXIT_ERROR
    out, err = capsys.readouterr()
    assert out == ""
    assert err == "Error: 'carpetas/fotos' ya existe.\n"


@pytest.mark.parametrize("user_path", ["/tmp/x", "../fuera"])
def test_invalid_path_exits_with_error_and_no_traceback(project_root, capsys, user_path):
    assert cli.main(["create", user_path]) == cli.EXIT_ERROR
    _, err = capsys.readouterr()
    assert err.startswith("Error: Ruta no válida")
    assert "Traceback" not in err
    assert not (project_root / "carpetas").exists()


def test_missing_project_root_is_reported(tmp_path, monkeypatch, capsys):
    fake_package = tmp_path / "src" / "prueba" / "__init__.py"
    fake_package.parent.mkdir(parents=True)
    fake_package.touch()
    real_find = sandbox.find_project_root
    monkeypatch.setattr(sandbox, "find_project_root", lambda: real_find(fake_package))

    assert cli.main(["create", "fotos"]) == cli.EXIT_ERROR
    _, err = capsys.readouterr()
    assert "No se encontró la raíz del proyecto" in err


def test_create_help_is_in_spanish(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["create", "--help"])
    assert excinfo.value.code == 0
    out, _ = capsys.readouterr()
    assert "uso: prueba create" in out
    assert "Crea una carpeta dentro de carpetas" in out
    assert "muestra esta ayuda y termina" in out
    assert not ENGLISH_MARKERS.search(out)


def test_create_without_path_is_usage_error_in_spanish(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["create"])
    assert excinfo.value.code == cli.EXIT_USAGE
    _, err = capsys.readouterr()
    assert "faltan los siguientes argumentos: ruta" in err
    assert not ENGLISH_MARKERS.search(err)


def test_unknown_command_is_usage_error_in_spanish(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["borrar", "x"])
    assert excinfo.value.code == cli.EXIT_USAGE
    _, err = capsys.readouterr()
    assert "opción no válida" in err
    assert not ENGLISH_MARKERS.search(err)


def test_no_command_shows_help(capsys):
    assert cli.main([]) == cli.EXIT_USAGE
    _, err = capsys.readouterr()
    assert "uso: prueba" in err
    assert "create" in err
