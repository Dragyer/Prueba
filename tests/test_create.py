import pytest

from prueba import cli, sandbox

from prueba.errors import (
    AlreadyExistsError,
    InvalidPathError,
    NotADirectoryInPathError,
    SymlinkNotAllowedError,
)
from prueba.commands.create import create_folder


@pytest.fixture
def base(tmp_path):
    return tmp_path / "carpetas"


def test_create_simple_folder(base):
    shown = create_folder(base, "fotos")
    assert shown == "carpetas/fotos"
    assert (base / "fotos").is_dir()


def test_create_with_missing_intermediates(base):
    shown = create_folder(base, "fotos/2024/verano")
    assert shown == "carpetas/fotos/2024/verano"
    assert (base / "fotos" / "2024" / "verano").is_dir()


def test_create_with_existing_intermediates(base):
    (base / "fotos" / "viejo").mkdir(parents=True)
    create_folder(base, "fotos/2024")
    assert (base / "fotos" / "2024").is_dir()
    assert (base / "fotos" / "viejo").is_dir()


def test_existing_folder_fails(base):
    (base / "fotos").mkdir(parents=True)
    with pytest.raises(AlreadyExistsError) as excinfo:
        create_folder(base, "fotos")
    assert "ya existe" in excinfo.value.message


def test_existing_file_with_same_name_fails(base):
    base.mkdir()
    (base / "notas").write_text("contenido")
    with pytest.raises(AlreadyExistsError):
        create_folder(base, "notas")
    assert (base / "notas").read_text() == "contenido"


def test_intermediate_file_fails_without_creating(base):
    base.mkdir()
    (base / "notas").write_text("contenido")
    with pytest.raises(NotADirectoryInPathError):
        create_folder(base, "notas/2024/x")
    assert (base / "notas").read_text() == "contenido"
    assert sorted(p.name for p in base.iterdir()) == ["notas"]


def test_final_symlink_is_rejected(base, tmp_path):
    base.mkdir()
    (base / "enlace").symlink_to(tmp_path)
    with pytest.raises(SymlinkNotAllowedError):
        create_folder(base, "enlace")


def test_invalid_path_does_not_create_carpetas(base):
    with pytest.raises(InvalidPathError):
        create_folder(base, "../fuera")
    assert not base.exists()


# --- CLI ----------------------------------------------------------------------


@pytest.fixture
def project_root(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "find_project_root", lambda: tmp_path)
    return tmp_path


def test_cli_create_prints_confirmation(project_root, capsys):
    assert cli.main(["create", "fotos/2024"]) == cli.EXIT_OK
    out, err = capsys.readouterr()
    assert out == "Carpeta creada: carpetas/fotos/2024\n"
    assert err == ""
    assert (project_root / "carpetas" / "fotos" / "2024").is_dir()


def test_cli_existing_folder_exits_with_error(project_root, capsys):
    (project_root / "carpetas" / "fotos").mkdir(parents=True)
    assert cli.main(["create", "fotos"]) == cli.EXIT_ERROR
    out, err = capsys.readouterr()
    assert out == ""
    assert err == "Error: 'carpetas/fotos' ya existe.\n"


@pytest.mark.parametrize("user_path", ["/tmp/x", "../fuera"])
def test_cli_invalid_path_exits_with_error(project_root, capsys, user_path):
    assert cli.main(["create", user_path]) == cli.EXIT_ERROR
    _, err = capsys.readouterr()
    assert err.startswith("Error: Ruta no válida")
    assert not (project_root / "carpetas").exists()


def test_cli_create_without_path_is_usage_error(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["create"])
    assert excinfo.value.code == cli.EXIT_USAGE
    _, err = capsys.readouterr()
    assert "faltan los siguientes argumentos: ruta" in err


def test_cli_create_help_is_in_spanish(capsys):
    with pytest.raises(SystemExit):
        cli.main(["create", "--help"])
    out, _ = capsys.readouterr()
    assert "uso: prueba create" in out
    assert "Crea una carpeta dentro de carpetas" in out


def test_create_is_listed_in_general_help(capsys):
    with pytest.raises(SystemExit):
        cli.main(["--help"])
    out, _ = capsys.readouterr()
    assert "create" in out
