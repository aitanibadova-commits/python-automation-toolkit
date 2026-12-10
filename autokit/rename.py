"""Rename many files at once using a pattern.

Placeholders available in the pattern:
    {n}     running number (padded, see `width`)
    {name}  original name without extension
    {ext}   original extension without the dot
    {date}  modification date, YYYY-MM-DD
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path


def new_names(files: list[Path], pattern: str, start: int = 1, width: int = 3) -> list[tuple[Path, Path]]:
    result = []
    for i, f in enumerate(sorted(files), start=start):
        date = datetime.fromtimestamp(f.stat().st_mtime).strftime("%Y-%m-%d")
        stem = pattern.format(n=str(i).zfill(width), name=f.stem, ext=f.suffix.lstrip("."), date=date)
        target = f.with_name(stem + f.suffix if "{ext}" not in pattern else stem)
        result.append((f, target))
    return result


def check_conflicts(pairs: list[tuple[Path, Path]]) -> list[Path]:
    targets = [t for _, t in pairs]
    sources = {s for s, _ in pairs}
    dup = {t for t in targets if targets.count(t) > 1}
    clash = {t for t in targets if t.exists() and t not in sources}
    return sorted(dup | clash)


def rename(files: list[Path], pattern: str, start: int = 1, width: int = 3, dry_run: bool = False):
    pairs = new_names(files, pattern, start, width)
    conflicts = check_conflicts(pairs)
    if conflicts:
        raise FileExistsError(", ".join(str(c) for c in conflicts))
    if dry_run:
        return pairs

    # Two passes so that a -> b, b -> c chains never overwrite anything.
    temp = []
    for i, (src, dst) in enumerate(pairs):
        tmp = src.with_name(f".autokit-tmp-{i}{src.suffix}")
        src.rename(tmp)
        temp.append((tmp, dst))
    for tmp, dst in temp:
        tmp.rename(dst)
    return pairs
