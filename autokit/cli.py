from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .csvstats import analyze
from .dupes import find_duplicates, wasted_bytes
from .organize import organize
from .rename import rename


def human(size: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def cmd_organize(args) -> int:
    moves = organize(Path(args.folder), dry_run=args.dry_run)
    for src, dst in moves:
        print(f"{src.name}  ->  {dst.parent.name}/{dst.name}")
    verb = "Would move" if args.dry_run else "Moved"
    print(f"\n{verb} {len(moves)} file(s).")
    return 0


def cmd_dupes(args) -> int:
    groups = find_duplicates(Path(args.folder))
    if not groups:
        print("No duplicates found.")
        return 0
    for group in groups:
        print(f"\n{human(group[0].stat().st_size)} x {len(group)}")
        for p in group:
            print(f"  {p}")
    print(f"\n{len(groups)} group(s), {human(wasted_bytes(groups))} can be freed.")
    return 0


def cmd_rename(args) -> int:
    files = [p for p in Path(args.folder).iterdir() if p.is_file() and not p.name.startswith(".")]
    if args.ext:
        wanted = {e.lower().lstrip(".") for e in args.ext}
        files = [f for f in files if f.suffix.lower().lstrip(".") in wanted]
    try:
        pairs = rename(files, args.pattern, args.start, args.width, dry_run=args.dry_run)
    except FileExistsError as e:
        print(f"Name conflict, nothing renamed: {e}", file=sys.stderr)
        return 1
    for src, dst in pairs:
        print(f"{src.name}  ->  {dst.name}")
    return 0


def cmd_csv(args) -> int:
    rows, cols = analyze(Path(args.file), encoding=args.encoding)
    print(f"{rows} rows, {len(cols)} columns\n")
    width = max(len(c["column"]) for c in cols)
    for c in cols:
        line = f"{c['column']:<{width}}  {c['type']:<6}  empty={c['empty']:<4} unique={c['unique']:<5}"
        if c["type"] == "number":
            line += f" min={c['min']:g} max={c['max']:g} mean={c['mean']:g}"
        print(line.rstrip())
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="autokit", description="Everyday file chores from the terminal.")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    o = sub.add_parser("organize", help="sort files into folders by type")
    o.add_argument("folder")
    o.add_argument("-n", "--dry-run", action="store_true", help="show what would happen")
    o.set_defaults(func=cmd_organize)

    d = sub.add_parser("dupes", help="find duplicate files")
    d.add_argument("folder")
    d.set_defaults(func=cmd_dupes)

    r = sub.add_parser("rename", help="bulk rename with a pattern")
    r.add_argument("folder")
    r.add_argument("pattern", help='e.g. "trip_{n}" or "{date}_{name}"')
    r.add_argument("--start", type=int, default=1)
    r.add_argument("--width", type=int, default=3)
    r.add_argument("--ext", nargs="*", help="only these extensions")
    r.add_argument("-n", "--dry-run", action="store_true")
    r.set_defaults(func=cmd_rename)

    c = sub.add_parser("csv", help="summarize a CSV file")
    c.add_argument("file")
    c.add_argument("--encoding", default="utf-8-sig")
    c.set_defaults(func=cmd_csv)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
