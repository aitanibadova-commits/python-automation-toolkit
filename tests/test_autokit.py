from pathlib import Path

import pytest

from autokit.csvstats import analyze
from autokit.dupes import find_duplicates, wasted_bytes
from autokit.organize import category_for, organize
from autokit.rename import rename


def make(path: Path, content: str = "x") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return path


def test_category_for():
    assert category_for(Path("photo.JPG")) == "Images"
    assert category_for(Path("notes.md")) == "Documents"
    assert category_for(Path("strange.xyz")) == "Other"


def test_organize_moves_and_keeps_both_on_clash(tmp_path):
    make(tmp_path / "a.png")
    make(tmp_path / "Images" / "a.png", "old")
    make(tmp_path / "report.pdf")
    make(tmp_path / ".hidden")

    organize(tmp_path)

    assert (tmp_path / "Images" / "a.png").read_text() == "old"
    assert (tmp_path / "Images" / "a (1).png").exists()
    assert (tmp_path / "Documents" / "report.pdf").exists()
    assert (tmp_path / ".hidden").exists()


def test_organize_dry_run_changes_nothing(tmp_path):
    make(tmp_path / "song.mp3")
    moves = organize(tmp_path, dry_run=True)
    assert len(moves) == 1
    assert (tmp_path / "song.mp3").exists()


def test_find_duplicates(tmp_path):
    make(tmp_path / "one.txt", "same content")
    make(tmp_path / "sub" / "two.txt", "same content")
    make(tmp_path / "three.txt", "different!!!")
    groups = find_duplicates(tmp_path)
    assert len(groups) == 1
    assert {p.name for p in groups[0]} == {"one.txt", "two.txt"}
    assert wasted_bytes(groups) == len("same content")


def test_rename_pattern(tmp_path):
    files = [make(tmp_path / n) for n in ("b.jpg", "a.jpg", "c.jpg")]
    rename(files, "trip_{n}")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["trip_001.jpg", "trip_002.jpg", "trip_003.jpg"]


def test_rename_refuses_conflicts(tmp_path):
    files = [make(tmp_path / "a.txt"), make(tmp_path / "b.txt")]
    make(tmp_path / "x.txt")
    with pytest.raises(FileExistsError):
        rename(files, "same")
    assert (tmp_path / "a.txt").exists()


def test_csv_summary(tmp_path):
    f = make(tmp_path / "data.csv", "city;price;note\nBaku;10,5;\nGanja;20;ok\n;;\n")
    rows, cols = analyze(f)
    assert rows == 2
    price = next(c for c in cols if c["column"] == "price")
    assert price["type"] == "number"
    assert price["min"] == 10.5 and price["max"] == 20
    note = next(c for c in cols if c["column"] == "note")
    assert note["empty"] == 1
