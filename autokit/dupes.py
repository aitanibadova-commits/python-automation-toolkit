"""Find duplicate files by content."""

from __future__ import annotations

import hashlib
from collections import defaultdict
from pathlib import Path

CHUNK = 1 << 20  # 1 MiB


def file_hash(path: Path) -> str:
    h = hashlib.blake2b(digest_size=20)
    with path.open("rb") as f:
        while chunk := f.read(CHUNK):
            h.update(chunk)
    return h.hexdigest()


def find_duplicates(folder: Path) -> list[list[Path]]:
    """Group files with identical content.

    Files are first grouped by size, so only same-size files get hashed.
    """
    by_size: dict[int, list[Path]] = defaultdict(list)
    for path in folder.expanduser().rglob("*"):
        if path.is_file() and not path.is_symlink():
            by_size[path.stat().st_size].append(path)

    groups = []
    for size, paths in by_size.items():
        if len(paths) < 2 or size == 0:
            continue
        by_hash: dict[str, list[Path]] = defaultdict(list)
        for p in paths:
            by_hash[file_hash(p)].append(p)
        groups.extend(sorted(g) for g in by_hash.values() if len(g) > 1)

    return sorted(groups, key=lambda g: (-g[0].stat().st_size, str(g[0])))


def wasted_bytes(groups: list[list[Path]]) -> int:
    return sum(g[0].stat().st_size * (len(g) - 1) for g in groups)
