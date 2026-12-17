import os
import stat

import pytest

from prueba import cli, sandbox
from prueba.commands.delete import FolderNotEmptyError, delete_folder
from prueba.errors import (
    FolderNotFoundError,
    InvalidPathError,
    NotADirectoryInPathError,
    OperationFailedError,
    SymlinkNotAllowedError,
)


@pytest.fixture
def base(tmp_path):
    base = tmp_path / "carpetas"
    base.mkdir()
    return base


# --- delete without --recursive --------------------------------------------------


def test_delete_empty_folder(base):
    (base / "fotos" / "2024").mkdir(parents=True)
    assert delete_folder(base, "fotos/2024") == "carpetas/fotos/2024"
    assert not (base / "fotos" / "2024").exists()
    assert (base / "fotos").is_dir()


def test_folder_with_contents_needs_recursive(base):
    (base / "fotos").mkdir()
    (base / "fotos" / "notas.txt").write_text("x")
    with pytest.raises(FolderNotEmptyError) as excinfo:
        delete_folder(base, "fotos")
    assert "no está vacía" in excinfo.value.message
    assert "--recursive" in excinfo.value.message
    assert (base / "fotos" / "notas.txt").read_text() == "x"


def test_missing_folder(base):
    with pytest.raises(FolderNotFoundError) as excinfo:
        delete_folder(base, "no-existe")
    assert excinfo.value.message == "'carpetas/no-existe' no existe."


def test_file_is_not_deleted(base):
    (base / "notas.txt").write_text("x")
    with pytest.raises(NotADirectoryInPathError):
        delete_folder(base, "notas.txt", recursive=True)
    assert (base / "notas.txt").read_text() == "x"


def test_symlink_is_not_deleted(base, tmp_path):
    target = tmp_path / "destino"
    target.mkdir()
    (target / "dato.txt").write_text("x")
    (base / "atajo").symlink_to(target)
    with pytest.raises(SymlinkNotAllowedError):
        delete_folder(base, "atajo", recursive=True)
    assert (base / "atajo").is_symlink()
    assert (target / "dato.txt").read_text() == "x"


def test_path_through_symlink_is_rejected(base, tmp_path):
    target = tmp_path / "destino"
    (target / "sub").mkdir(parents=True)
    (base / "atajo").symlink_to(target)
    with pytest.raises(SymlinkNotAllowedError):
        delete_folder(base, "atajo/sub", recursive=True)
    assert (target / "sub").is_dir()


@pytest.mark.parametrize("user_path", [".", "/", "", "../x", "fotos/.."])
def test_carpetas_itself_and_outside_paths_are_rejected(base, user_path):
    (base / "fotos").mkdir()
    with pytest.raises(InvalidPathError):
        delete_folder(base, user_path, recursive=True)
    assert (base / "fotos").is_dir()


# --- delete with --recursive -----------------------------------------------------


def test_recursive_deletes_contents(base):
    (base / "fotos" / "2024" / "verano").mkdir(parents=True)
    (base / "fotos" / "2024" / "foto.jpg").write_text("x")
    (base / "fotos" / "notas.txt").write_text("x")
    assert delete_folder(base, "fotos", recursive=True) == "carpetas/fotos"
    assert not (base / "fotos").exists()
    assert base.is_dir()


def test_recursive_does_not_follow_inner_symlinks(base, tmp_path):
    outside = tmp_path / "fuera"
    (outside / "sub").mkdir(parents=True)
    (outside / "importante.txt").write_text("no borrar")
    (base / "fotos").mkdir()
    (base / "fotos" / "atajo").symlink_to(outside)
    (base / "fotos" / "archivo-enlace").symlink_to(outside / "importante.txt")

    delete_folder(base, "fotos", recursive=True)

    assert not (base / "fotos").exists()
    assert (outside / "importante.txt").read_text() == "no borrar"
    assert (outside / "sub").is_dir()


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores directory permissions")
def test_recursive_error_is_translated(base):
    locked = base / "fotos" / "bloqueada"
    locked.mkdir(parents=True)
    (locked / "dato.txt").write_text("x")
    locked.chmod(stat.S_IRUSR | stat.S_IXUSR)  # cannot delete entries inside
    try:
        with pytest.raises(OperationFailedError) as excinfo:
            delete_folder(base, "fotos", recursive=True)
        assert "carpetas/fotos/bloqueada" in excinfo.value.message
        assert "permiso denegado" in excinfo.value.message
    finally:
        locked.chmod(stat.S_IRWXU)


# --- CLI ---------------------------------------------------------------------------


@pytest.fixture
def project_root(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "find_project_root", lambda: tmp_path)
    return tmp_path


def test_cli_delete_empty(project_root, capsys):
    (project_root / "carpetas" / "fotos").mkdir(parents=True)
    assert cli.main(["delete", "fotos"]) == cli.EXIT_OK
    out, err = capsys.readouterr()
    assert out == "Carpeta borrada: carpetas/fotos\n"
    assert err == ""


@pytest.mark.parametrize("flag", ["-r", "--recursive"])
def test_cli_delete_recursive(project_root, capsys, flag):
    (project_root / "carpetas" / "fotos" / "2024").mkdir(parents=True)
    assert cli.main(["delete", flag, "fotos"]) == cli.EXIT_OK
    out, _ = capsys.readouterr()
    assert out == "Carpeta borrada con todo su contenido: carpetas/fotos\n"
    assert not (project_root / "carpetas" / "fotos").exists()


def test_cli_not_empty_is_error(project_root, capsys):
    (project_root / "carpetas" / "fotos" / "2024").mkdir(parents=True)
    assert cli.main(["delete", "fotos"]) == cli.EXIT_ERROR
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith("Error: 'carpetas/fotos' no está vacía.")


def test_cli_missing_path_is_usage_error(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["delete"])
    assert excinfo.value.code == cli.EXIT_USAGE
    _, err = capsys.readouterr()
    assert "faltan los siguientes argumentos: ruta" in err


def test_cli_delete_help_is_in_spanish(capsys):
    with pytest.raises(SystemExit):
        cli.main(["delete", "--help"])
    out, _ = capsys.readouterr()
    assert "uso: prueba delete [-h] [-r] ruta" in out
    assert "no se puede deshacer" in out


def test_delete_is_listed_in_general_help(capsys):
    with pytest.raises(SystemExit):
        cli.main(["--help"])
    out, _ = capsys.readouterr()
    assert "delete" in out
