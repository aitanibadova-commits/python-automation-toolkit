"""Sort the files of a folder into subfolders by type."""

from __future__ import annotations

import shutil
from pathlib import Path

CATEGORIES: dict[str, set[str]] = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".heic", ".svg", ".bmp"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt", ".pptx", ".xlsx", ".csv"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Audio": {".mp3", ".wav", ".flac", ".m4a", ".ogg"},
    "Video": {".mp4", ".mov", ".mkv", ".avi", ".webm"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".json", ".sh", ".sql"},
    "Installers": {".exe", ".msi", ".dmg", ".apk", ".deb"},
}

OTHER = "Other"


def category_for(path: Path) -> str:
    ext = path.suffix.lower()
    for name, extensions in CATEGORIES.items():
        if ext in extensions:
            return name
    return OTHER


def unique_target(target: Path) -> Path:
    """Return a path that does not exist yet: report.pdf -> report (1).pdf."""
    if not target.exists():
        return target
    n = 1
    while True:
        candidate = target.with_name(f"{target.stem} ({n}){target.suffix}")
        if not candidate.exists():
            return candidate
        n += 1


def plan(folder: Path) -> list[tuple[Path, Path]]:
    moves = []
    for item in sorted(folder.iterdir()):
        if item.is_file() and not item.name.startswith("."):
            moves.append((item, folder / category_for(item) / item.name))
    return moves


def organize(folder: Path, dry_run: bool = False) -> list[tuple[Path, Path]]:
    folder = folder.expanduser().resolve()
    if not folder.is_dir():
        raise NotADirectoryError(folder)

    done = []
    for src, dst in plan(folder):
        dst = unique_target(dst)
        if not dry_run:
            dst.parent.mkdir(exist_ok=True)
            shutil.move(str(src), dst)
        done.append((src, dst))
    return done
