import os

import pytest

from prueba import cli, sandbox
from prueba.commands.update import (
    MoveIntoItselfError,
    SameFolderError,
    rename_noreplace,
    update_folder,
)
from prueba.errors import (
    AlreadyExistsError,
    FolderNotFoundError,
    InvalidPathError,
    NotADirectoryInPathError,
    SymlinkNotAllowedError,
)


@pytest.fixture
def base(tmp_path):
    base = tmp_path / "carpetas"
    base.mkdir()
    return base


def _open(path):
    return os.open(path, os.O_RDONLY | os.O_DIRECTORY)


# --- rename_noreplace -------------------------------------------------------------


def test_rename_noreplace_success(tmp_path):
    (tmp_path / "a").mkdir()
    fd = _open(tmp_path)
    try:
        rename_noreplace(fd, "a", fd, "b")
    finally:
        os.close(fd)
    assert (tmp_path / "b").is_dir()
    assert not (tmp_path / "a").exists()


def test_rename_noreplace_never_replaces_empty_folder(tmp_path):
    (tmp_path / "a" / "dentro").mkdir(parents=True)
    (tmp_path / "b").mkdir()
    fd = _open(tmp_path)
    try:
        with pytest.raises(FileExistsError):
            rename_noreplace(fd, "a", fd, "b")
    finally:
        os.close(fd)
    assert (tmp_path / "a" / "dentro").is_dir()
    assert list((tmp_path / "b").iterdir()) == []


def test_rename_noreplace_missing_origin(tmp_path):
    fd = _open(tmp_path)
    try:
        with pytest.raises(FileNotFoundError):
            rename_noreplace(fd, "no-existe", fd, "b")
    finally:
        os.close(fd)


# --- update_folder: success ---------------------------------------------------------


def test_rename_in_same_parent(base):
    (base / "fotos" / "2024").mkdir(parents=True)
    (base / "fotos" / "2024" / "foto.jpg").write_text("x")
    result = update_folder(base, "fotos/2024", "fotos/viejas")
    assert (result.origin, result.destination, result.moved) == (
        "carpetas/fotos/2024",
        "carpetas/fotos/viejas",
        False,
    )
    assert (base / "fotos" / "viejas" / "foto.jpg").read_text() == "x"
    assert not (base / "fotos" / "2024").exists()


def test_move_to_another_folder(base):
    (base / "fotos" / "2024" / "verano").mkdir(parents=True)
    (base / "archivo").mkdir()
    result = update_folder(base, "fotos/2024", "archivo/2024")
    assert result.moved is True
    assert (base / "archivo" / "2024" / "verano").is_dir()
    assert not (base / "fotos" / "2024").exists()


# --- "Origen válido" ------------------------------------------------------------------


def test_missing_origin(base):
    with pytest.raises(FolderNotFoundError) as excinfo:
        update_folder(base, "no-existe", "otra")
    assert excinfo.value.message == "'carpetas/no-existe' no existe."


def test_origin_is_file(base):
    (base / "notas.txt").write_text("x")
    with pytest.raises(NotADirectoryInPathError):
        update_folder(base, "notas.txt", "otras.txt")
    assert (base / "notas.txt").exists()
    assert not (base / "otras.txt").exists()


def test_origin_is_symlink(base, tmp_path):
    (base / "atajo").symlink_to(tmp_path)
    with pytest.raises(SymlinkNotAllowedError):
        update_folder(base, "atajo", "otro")
    assert (base / "atajo").is_symlink()


# --- "Destino válido" -----------------------------------------------------------------


def test_destination_exists_even_if_empty(base):
    (base / "fotos" / "foto.jpg").mkdir(parents=True)
    (base / "videos").mkdir()
    with pytest.raises(AlreadyExistsError) as excinfo:
        update_folder(base, "fotos", "videos")
    assert excinfo.value.message == "'carpetas/videos' ya existe."
    assert (base / "fotos" / "foto.jpg").exists()
    assert list((base / "videos").iterdir()) == []


def test_destination_parent_missing(base):
    (base / "fotos").mkdir()
    with pytest.raises(FolderNotFoundError) as excinfo:
        update_folder(base, "fotos", "archivo/fotos")
    assert excinfo.value.message == "'carpetas/archivo' no existe."
    assert (base / "fotos").is_dir()
    assert not (base / "archivo").exists()


def test_destination_through_symlink(base, tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (base / "fotos").mkdir()
    (base / "atajo").symlink_to(outside)
    with pytest.raises(SymlinkNotAllowedError):
        update_folder(base, "fotos", "atajo/fotos")
    assert list(outside.iterdir()) == []
    assert (base / "fotos").is_dir()


@pytest.mark.parametrize("destination", ["../fuera", "/tmp/x"])
def test_destination_outside_is_rejected(base, destination):
    (base / "fotos").mkdir()
    with pytest.raises(InvalidPathError):
        update_folder(base, "fotos", destination)
    assert (base / "fotos").is_dir()


# --- "Movimientos imposibles" ---------------------------------------------------------


def test_move_into_itself(base):
    (base / "fotos" / "2024").mkdir(parents=True)
    with pytest.raises(MoveIntoItselfError) as excinfo:
        update_folder(base, "fotos", "fotos/2024/fotos")
    assert "dentro de sí misma" in excinfo.value.message
    assert (base / "fotos" / "2024").is_dir()


def test_same_origin_and_destination(base):
    (base / "fotos").mkdir()
    with pytest.raises(SameFolderError) as excinfo:
        update_folder(base, "fotos", "fotos/")
    assert "misma carpeta" in excinfo.value.message


def test_similar_prefix_is_not_inside(base):
    (base / "fotos").mkdir()
    update_folder(base, "fotos", "fotos2")
    assert (base / "fotos2").is_dir()


# --- CLI ------------------------------------------------------------------------------


@pytest.fixture
def project_root(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "find_project_root", lambda: tmp_path)
    return tmp_path


def test_cli_rename(project_root, capsys):
    (project_root / "carpetas" / "fotos" / "2024").mkdir(parents=True)
    assert cli.main(["update", "fotos/2024", "fotos/viejas"]) == cli.EXIT_OK
    out, err = capsys.readouterr()
    assert out == "Carpeta renombrada: carpetas/fotos/2024 -> carpetas/fotos/viejas\n"
    assert err == ""


def test_cli_move(project_root, capsys):
    (project_root / "carpetas" / "fotos" / "2024").mkdir(parents=True)
    (project_root / "carpetas" / "archivo").mkdir()
    assert cli.main(["update", "fotos/2024", "archivo/2024"]) == cli.EXIT_OK
    out, _ = capsys.readouterr()
    assert out == "Carpeta movida: carpetas/fotos/2024 -> carpetas/archivo/2024\n"


def test_cli_error(project_root, capsys):
    assert cli.main(["update", "no-existe", "otra"]) == cli.EXIT_ERROR
    out, err = capsys.readouterr()
    assert out == ""
    assert err == "Error: 'carpetas/no-existe' no existe.\n"


def test_cli_missing_destination_is_usage_error(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["update", "fotos"])
    assert excinfo.value.code == cli.EXIT_USAGE
    _, err = capsys.readouterr()
    assert "faltan los siguientes argumentos: destino" in err


def test_cli_update_help_is_in_spanish(capsys):
    with pytest.raises(SystemExit):
        cli.main(["update", "--help"])
    out, _ = capsys.readouterr()
    assert "uso: prueba update [-h] origen destino" in out
    assert "Renombra o mueve una carpeta" in out


def test_update_is_listed_in_general_help(capsys):
    with pytest.raises(SystemExit):
        cli.main(["--help"])
    out, _ = capsys.readouterr()
    assert "update" in out
