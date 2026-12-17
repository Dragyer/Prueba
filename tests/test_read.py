import pytest

from prueba import cli, sandbox
from prueba.commands.read import (
    Entry,
    EntryKind,
    FolderListing,
    format_listing,
    list_folder,
)
from prueba.errors import (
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


def _names(listing):
    return [(entry.name, entry.kind) for entry in listing.entries]


# --- list_folder ----------------------------------------------------------------


def test_list_folder(base):
    (base / "fotos" / "2024").mkdir(parents=True)
    (base / "fotos" / "notas.txt").write_text("x")
    listing = list_folder(base, "fotos")
    assert listing.shown_path == "carpetas/fotos"
    assert _names(listing) == [("2024", EntryKind.DIRECTORY), ("notas.txt", EntryKind.OTHER)]


def test_list_root_without_path(base):
    (base / "fotos").mkdir()
    listing = list_folder(base)
    assert listing.shown_path == "carpetas"
    assert _names(listing) == [("fotos", EntryKind.DIRECTORY)]


def test_root_is_created_when_missing(tmp_path):
    listing = list_folder(tmp_path / "carpetas")
    assert listing.entries == ()
    assert (tmp_path / "carpetas").is_dir()


def test_only_one_level(base):
    (base / "fotos" / "2024" / "verano").mkdir(parents=True)
    assert [e.name for e in list_folder(base, "fotos").entries] == ["2024"]


def test_order_and_kinds(base, tmp_path):
    folder = base / "mezcla"
    folder.mkdir()
    (folder / "b.txt").write_text("x")
    (folder / "zeta").mkdir()
    (folder / "alfa").mkdir()
    (folder / ".oculto").write_text("x")
    (folder / "atajo").symlink_to(tmp_path)
    assert _names(list_folder(base, "mezcla")) == [
        ("alfa", EntryKind.DIRECTORY),
        ("zeta", EntryKind.DIRECTORY),
        (".oculto", EntryKind.OTHER),
        ("atajo", EntryKind.SYMLINK),
        ("b.txt", EntryKind.OTHER),
    ]


def test_symlink_is_not_followed(base, tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secreto.txt").write_text("x")
    (base / "fotos").mkdir()
    (base / "fotos" / "atajo").symlink_to(outside)
    listing = list_folder(base, "fotos")
    assert _names(listing) == [("atajo", EntryKind.SYMLINK)]


def test_missing_folder_fails(base):
    with pytest.raises(FolderNotFoundError):
        list_folder(base, "no-existe")


def test_file_path_fails(base):
    (base / "notas.txt").write_text("x")
    with pytest.raises(NotADirectoryInPathError):
        list_folder(base, "notas.txt")


def test_symlink_path_fails(base, tmp_path):
    (base / "atajo").symlink_to(tmp_path)
    with pytest.raises(SymlinkNotAllowedError):
        list_folder(base, "atajo")


@pytest.mark.parametrize("user_path", ["", ".", "../", "/tmp"])
def test_explicit_invalid_paths_fail(base, user_path):
    with pytest.raises(InvalidPathError):
        list_folder(base, user_path)


# --- format_listing -------------------------------------------------------------


def test_format_listing():
    listing = FolderListing(
        "carpetas/fotos",
        (
            Entry("2024", EntryKind.DIRECTORY),
            Entry("atajo", EntryKind.SYMLINK),
            Entry("notas.txt", EntryKind.OTHER),
        ),
    )
    assert format_listing(listing) == (
        "Contenido de carpetas/fotos:\n  2024/\n  atajo@\n  notas.txt"
    )


def test_format_empty_folder():
    assert format_listing(FolderListing("carpetas/vacia", ())) == "carpetas/vacia está vacía."


def test_format_non_printable_name():
    listing = FolderListing("carpetas", (Entry("raro\nnombre", EntryKind.OTHER),))
    assert format_listing(listing) == "Contenido de carpetas:\n  'raro\\nnombre'"


# --- CLI ------------------------------------------------------------------------


@pytest.fixture
def project_root(tmp_path, monkeypatch):
    monkeypatch.setattr(sandbox, "find_project_root", lambda: tmp_path)
    return tmp_path


def test_cli_read(project_root, capsys):
    (project_root / "carpetas" / "fotos" / "2024").mkdir(parents=True)
    assert cli.main(["read", "fotos"]) == cli.EXIT_OK
    out, err = capsys.readouterr()
    assert out == "Contenido de carpetas/fotos:\n  2024/\n"
    assert err == ""


def test_cli_read_root(project_root, capsys):
    (project_root / "carpetas" / "fotos").mkdir(parents=True)
    assert cli.main(["read"]) == cli.EXIT_OK
    out, _ = capsys.readouterr()
    assert out == "Contenido de carpetas:\n  fotos/\n"


def test_cli_read_empty(project_root, capsys):
    (project_root / "carpetas" / "vacia").mkdir(parents=True)
    assert cli.main(["read", "vacia"]) == cli.EXIT_OK
    out, _ = capsys.readouterr()
    assert out == "carpetas/vacia está vacía.\n"


def test_cli_read_missing(project_root, capsys):
    assert cli.main(["read", "no-existe"]) == cli.EXIT_ERROR
    out, err = capsys.readouterr()
    assert out == ""
    assert err == "Error: 'carpetas/no-existe' no existe.\n"


def test_cli_read_help_is_in_spanish(capsys):
    with pytest.raises(SystemExit) as excinfo:
        cli.main(["read", "--help"])
    assert excinfo.value.code == 0
    out, _ = capsys.readouterr()
    assert "uso: prueba read [-h] [ruta]" in out
    assert "Muestra el contenido directo de una carpeta" in out


def test_read_is_listed_in_general_help(capsys):
    with pytest.raises(SystemExit):
        cli.main(["--help"])
    out, _ = capsys.readouterr()
    assert "read" in out
