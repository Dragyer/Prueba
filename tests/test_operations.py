import pytest

from prueba.errors import (
    AlreadyExistsError,
    InvalidPathError,
    NotADirectoryInPathError,
    SymlinkNotAllowedError,
)
from prueba.operations import create_folder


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
