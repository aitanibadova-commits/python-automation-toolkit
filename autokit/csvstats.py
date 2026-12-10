"""Quick summary of a CSV file: column types, empty cells, min/max/mean."""

from __future__ import annotations

import csv
import statistics
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class Column:
    name: str
    values: list[str] = field(default_factory=list)

    @property
    def filled(self) -> list[str]:
        return [v for v in self.values if v.strip()]

    @property
    def numbers(self) -> list[float] | None:
        nums = []
        for v in self.filled:
            try:
                nums.append(float(v.replace(",", ".").replace(" ", "")))
            except ValueError:
                return None
        return nums or None

    def summary(self) -> dict:
        info = {
            "column": self.name,
            "type": "number" if self.numbers else "text",
            "empty": len(self.values) - len(self.filled),
            "unique": len(set(self.filled)),
        }
        nums = self.numbers
        if nums:
            info.update(min=min(nums), max=max(nums), mean=round(statistics.fmean(nums), 2))
        return info


def sniff_dialect(sample: str):
    try:
        return csv.Sniffer().sniff(sample, delimiters=",;\t|")
    except csv.Error:
        return csv.excel


def analyze(path: Path, encoding: str = "utf-8-sig") -> tuple[int, list[dict]]:
    text = path.read_text(encoding=encoding)
    reader = csv.reader(text.splitlines(), sniff_dialect(text[:4096]))
    header = next(reader)
    columns = [Column(h.strip() or f"col{i + 1}") for i, h in enumerate(header)]
    rows = 0
    for row in reader:
        if not any(cell.strip() for cell in row):
            continue
        rows += 1
        for col, value in zip(columns, row + [""] * (len(columns) - len(row))):
            col.values.append(value)
    return rows, [c.summary() for c in columns]
