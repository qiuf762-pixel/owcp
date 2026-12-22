#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rebuild index.json from OWCP cards. Zero dependencies.

The index is a derived artifact. Never edit it by hand: re-run this script.
Extension fields (anything outside the 13 standard fields) are kept as-is.

Usage:
    python tools/build_index.py demo-vault/ --out demo-vault/index.json
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate import (  # noqa: E402
    RULES, is_card_candidate, parse_frontmatter, split_frontmatter, walk,
)

FIELDS = list(RULES["required_fields"]) + list(RULES["optional_fields"])


def card_record(path, root):
    text = open(path, encoding="utf-8", errors="ignore").read()
    fm_lines, _ = split_frontmatter(text)
    fm, _ = parse_frontmatter(fm_lines or [])
    rec = {"file": os.path.relpath(path, root).replace("\\", "/")}
    for k in FIELDS:
        if k in fm:
            rec[k] = fm[k]
    for k, v in fm.items():
        if k not in rec:
            rec[k] = v          # extension fields are kept, not dropped
    return rec


def main():
    ap = argparse.ArgumentParser(description="Build OWCP index.json")
    ap.add_argument("vault", help="vault directory")
    ap.add_argument("--out", default=None,
                    help="output path (default: <vault>/index.json)")
    args = ap.parse_args()

    root = os.path.abspath(args.vault)
    out = args.out or os.path.join(root, "index.json")
    cards = []
    for fp in sorted(walk(root)):
        text = open(fp, encoding="utf-8", errors="ignore").read()
        if is_card_candidate(fp, text, root):
            cards.append(card_record(fp, root))

    cards.sort(key=lambda c: c["file"])
    index = {
        "profile": "owcp",
        "profile_version": RULES.get("version", "1.1"),
        "total": len(cards),
        "cards": cards,
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)
    print("index written: %s (%d cards)" % (out, len(cards)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
