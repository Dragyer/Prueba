import os
from pathlib import Path

import pytest

from prueba import sandbox
from prueba.errors import (
    FolderNotFoundError,
    InvalidPathError,
    NotADirectoryInPathError,
    ProjectRootNotFoundError,
    SymlinkNotAllowedError,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]


# --- parse_user_path: "Rutas relativas a carpetas" ---------------------------


def test_multi_level_path_is_split_into_segments():
    assert sandbox.parse_user_path("fotos/2024") == ("fotos", "2024")


def test_empty_and_dot_segments_are_dropped():
    assert sandbox.parse_user_path("fotos//2024/./") == ("fotos", "2024")


def test_display_path_starts_with_carpetas():
    assert sandbox.display_path(("fotos", "2024")) == "carpetas/fotos/2024"


# --- parse_user_path: "Rechazo de rutas no válidas" ---------------------------


@pytest.mark.parametrize("user_path", ["/tmp/x", "/", "//fotos"])
def test_absolute_paths_are_rejected(user_path):
    with pytest.raises(InvalidPathError):
        sandbox.parse_user_path(user_path)


@pytest.mark.parametrize("user_path", ["..", "../fuera", "fotos/../../fuera", "fotos/.."])
def test_parent_segments_are_rejected(user_path):
    with pytest.raises(InvalidPathError):
        sandbox.parse_user_path(user_path)


@pytest.mark.parametrize("user_path", ["", ".", "./", ".//."])
def test_empty_paths_are_rejected(user_path):
    with pytest.raises(InvalidPathError):
        sandbox.parse_user_path(user_path)


def test_nul_character_is_rejected():
    with pytest.raises(InvalidPathError):
        sandbox.parse_user_path("fo\0tos")


def test_rejection_message_is_in_spanish():
    with pytest.raises(InvalidPathError) as excinfo:
        sandbox.parse_user_path("../fuera")
    assert "Ruta no válida" in excinfo.value.message


# --- "Ubicación del directorio carpetas" -------------------------------------


def test_project_root_does_not_depend_on_cwd(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    root = sandbox.find_project_root()
    assert root == PROJECT_ROOT
    assert sandbox.carpetas_path(root) == PROJECT_ROOT / "carpetas"


def test_project_root_requires_pyproject(tmp_path):
    fake_package = tmp_path / "src" / "prueba" / "__init__.py"
    fake_package.parent.mkdir(parents=True)
    fake_package.touch()
    with pytest.raises(ProjectRootNotFoundError):
        sandbox.find_project_root(fake_package)


# --- "Creación automática del directorio carpetas" ---------------------------


def test_carpetas_is_created_when_missing(tmp_path):
    base = tmp_path / "carpetas"
    with sandbox.open_carpetas(base) as fd:
        assert os.path.samestat(os.fstat(fd), os.stat(base))
    assert base.is_dir()


def test_existing_carpetas_is_reused(tmp_path):
    base = tmp_path / "carpetas"
    base.mkdir()
    (base / "dentro").mkdir()
    with sandbox.open_carpetas(base):
        pass
    assert (base / "dentro").is_dir()


def test_carpetas_as_file_is_rejected(tmp_path):
    base = tmp_path / "carpetas"
    base.write_text("no soy una carpeta")
    with pytest.raises(NotADirectoryInPathError):
        with sandbox.open_carpetas(base):
            pass
    assert base.read_text() == "no soy una carpeta"


def test_carpetas_as_symlink_is_rejected(tmp_path):
    real = tmp_path / "real"
    real.mkdir()
    base = tmp_path / "carpetas"
    base.symlink_to(real)
    with pytest.raises(SymlinkNotAllowedError):
        with sandbox.open_carpetas(base):
            pass


# --- open_path and "Rechazo de enlaces simbólicos" ---------------------------


def test_open_path_creates_missing_segments(tmp_path):
    base = tmp_path / "carpetas"
    with sandbox.open_carpetas(base) as fd:
        with sandbox.open_path(fd, ("a", "b", "c"), create_missing=True):
            pass
    assert (base / "a" / "b" / "c").is_dir()


def test_symlink_pointing_outside_is_rejected(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    base = tmp_path / "carpetas"
    base.mkdir()
    (base / "atajo").symlink_to(outside)

    with sandbox.open_carpetas(base) as fd:
        with pytest.raises(SymlinkNotAllowedError) as excinfo:
            with sandbox.open_path(fd, ("atajo", "nueva"), create_missing=True):
                pass

    assert "carpetas/atajo" in excinfo.value.message
    assert list(outside.iterdir()) == []


def test_symlink_pointing_inside_is_rejected(tmp_path):
    base = tmp_path / "carpetas"
    (base / "real").mkdir(parents=True)
    (base / "alias").symlink_to(base / "real")

    with sandbox.open_carpetas(base) as fd:
        with pytest.raises(SymlinkNotAllowedError):
            with sandbox.open_path(fd, ("alias", "nueva"), create_missing=True):
                pass

    assert list((base / "real").iterdir()) == []


def test_open_path_closes_its_descriptors(tmp_path):
    base = tmp_path / "carpetas"
    with sandbox.open_carpetas(base) as fd:
        before = set(os.listdir("/proc/self/fd"))
        with sandbox.open_path(fd, ("a", "b"), create_missing=True):
            pass
        with pytest.raises(SymlinkNotAllowedError):
            (base / "a" / "enlace").symlink_to(tmp_path)
            with sandbox.open_path(fd, ("a", "enlace", "x"), create_missing=True):
                pass
        after = set(os.listdir("/proc/self/fd"))
    assert before == after


def test_missing_segment_raises_not_found(tmp_path):
    base = tmp_path / "carpetas"
    (base / "fotos").mkdir(parents=True)
    with sandbox.open_carpetas(base) as fd:
        with pytest.raises(FolderNotFoundError) as excinfo:
            with sandbox.open_path(fd, ("fotos", "2024", "verano")):
                pass
    assert excinfo.value.message == "'carpetas/fotos/2024' no existe."
    assert not (base / "fotos" / "2024").exists()


def test_open_path_opens_existing_folder(tmp_path):
    base = tmp_path / "carpetas"
    (base / "fotos" / "2024").mkdir(parents=True)
    with sandbox.open_carpetas(base) as fd:
        with sandbox.open_path(fd, ("fotos", "2024")) as target_fd:
            assert os.path.samestat(os.fstat(target_fd), os.stat(base / "fotos" / "2024"))
