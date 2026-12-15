"""CLI for dist-merkle-sync."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import __version__
from .core import build_tree, sync_plan


def build_parser():
    p = argparse.ArgumentParser(
        prog="dist-merkle-sync", description="Compare replica item lists with Merkle roots."
    )
    sub = p.add_subparsers(dest="command", required=True)
    root = sub.add_parser("root", help="print the Merkle root of a file")
    root.add_argument("file", type=Path)
    root.add_argument("--json", action="store_true")
    diff = sub.add_parser("diff", help="compute a sync plan between two files")
    diff.add_argument("local", type=Path)
    diff.add_argument("remote", type=Path)
    diff.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _items(path):
    return [
        line.rstrip("\n")
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "root":
        tree = build_tree(_items(args.file))
        result = {"root": tree.root_hex(), "items": len(tree.items)}
    else:
        result = sync_plan(_items(args.local), _items(args.remote))
    print(json.dumps(result, indent=2) if args.json else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
