# autokit

![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Tests](https://github.com/aitanibadova-commits/python-automation-toolkit/actions/workflows/tests.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-green)

Small command-line tools for the boring file chores: sorting a messy Downloads folder,
finding duplicate photos, renaming a batch of files, and getting a quick look at a CSV.
Only the standard library, no dependencies.

## Install

```bash
git clone https://github.com/aitanibadova-commits/python-automation-toolkit
cd python-automation-toolkit
pip install -e .
```

## Commands

### `organize` — sort files by type

```bash
autokit organize ~/Downloads --dry-run   # preview
autokit organize ~/Downloads
```

Files go into `Images/`, `Documents/`, `Archives/`, `Audio/`, `Video/`, `Code/`, `Installers/`
or `Other/`. Nothing is overwritten: if `Images/a.png` already exists the new file becomes `a (1).png`.

### `dupes` — find duplicate files

```bash
autokit dupes ~/Pictures
```

Files are grouped by size first, and only same-size files are hashed (BLAKE2), so it stays fast
on big folders.

### `rename` — bulk rename

```bash
autokit rename ./photos "trip_{n}" --ext jpg png   # trip_001.jpg, trip_002.jpg …
autokit rename ./scans "{date}_{name}" --dry-run   # 2026-11-30_scan.pdf
```

| Placeholder | Meaning |
|---|---|
| `{n}` | running number, padded with `--width` (default 3) |
| `{name}` | original name without extension |
| `{ext}` | original extension |
| `{date}` | modification date, `YYYY-MM-DD` |

If two files would end up with the same name, nothing is renamed.

### `csv` — summarize a CSV

```bash
autokit csv sales.csv
```

```
120 rows, 4 columns

date    text    empty=0    unique=31
city    text    empty=2    unique=6
amount  number  empty=0    unique=97    min=4.5 max=980 mean=212.4
```

Delimiter (`,` `;` tab `|`) is detected automatically, and decimal commas work.

## Tests

```bash
pip install -e ".[dev]"
pytest
```

## License

MIT
