#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OWCP validator. Zero dependencies, Python 3.8+.

Usage:
    python tools/validate.py demo-vault/
    python tools/validate.py demo-vault/ --json
    python tools/validate.py path/to/cards --quiet

Exit codes: 0 = no E1/E2, 1 = has E1/E2, 2 = nothing to validate.
"""

import argparse
import json
import os
import re
import sys

SECTIONS = ["一句话讲透", "机制拆解", "用途与场景", "正文", "相关卡片"]
TYPES = ("weapon", "concept", "case")
GRADES = ("A", "B", "C", "D")
CITATION = ("white", "gray", "black")
REQUIRED = (
    "type", "title", "description", "tags", "categories",
    "grade", "resource", "source_from", "timestamp", "owcp_version",
)
THEME_RE = re.compile(r"^[WC][0-9]+$")
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
VER_RE = re.compile(r"^[0-9]+\.[0-9]+$")
LINK_RE = re.compile(r"^\s*[-*]\s*\[[^\]]*\]\(([^)]+)\)")


# ---------- parsing ----------

def split_frontmatter(text):
    """Return (frontmatter_lines, body) or (None, text) if no frontmatter."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    if text.startswith("\ufeff"):
        text = text[1:]
    if not text.startswith("---\n") and text != "---":
        return None, text
    lines = text.split("\n")
    if lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], "\n".join(lines[i + 1:])
    return None, text


def _parse_array(raw):
    """Parse a YAML flow array of strings, e.g. ["a", "b"]."""
    s = raw.strip()
    if s.startswith("["):
        s = s[1:]
    if s.endswith("]"):
        s = s[:-1]
    if not s.strip():
        return []
    try:
        val = json.loads("[" + s + "]")
        if isinstance(val, list):
            return [str(x) for x in val]
    except Exception:
        pass
    out, buf, quote = [], "", None
    for ch in s:
        if quote:
            if ch == quote:
                quote = None
            else:
                buf += ch
        elif ch in "\"'":
            quote = ch
        elif ch == ",":
            out.append(buf.strip())
            buf = ""
        else:
            buf += ch
    if buf.strip():
        out.append(buf.strip())
    return out


def _unquote(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        inner = s[1:-1]
        if s[0] == '"':
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
        else:
            inner = inner.replace("''", "'")
        return inner
    return s


def parse_value(raw):
    """Scalar value. Empty / null / ~ become None (meaning: not set)."""
    s = raw.strip()
    if s.startswith("["):
        return _parse_array(s)
    if s.startswith("'") or s.startswith('"'):
        return _unquote(s)
    low = s.lower()
    if low in ("true", "false"):
        return low == "true"
    if s == "" or low in ("null", "~"):
        return None
    return s


def parse_frontmatter(lines):
    """Parse the small YAML subset used by OWCP.

    Supports: `key: value`, `key: [a, b]`, `key:` followed by `- item` lines.
    """
    fm = {}
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        m = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2)
        if val.strip() == "":
            items, j = [], i + 1
            while j < n and re.match(r"^\s*-\s+", lines[j]):
                items.append(_unquote(re.sub(r"^\s*-\s+", "", lines[j]).strip()))
                j += 1
            if items:
                fm[key] = items
                i = j
                continue
            fm[key] = None
            i += 1
            continue
        fm[key] = parse_value(val)
        i += 1
    return fm


# ---------- validation ----------

def _rel_parts(path, root):
    rel = os.path.relpath(path, root) if root else path
    return rel.replace("\\", "/").split("/")


def is_card_candidate(path, text, root=None):
    """A .md file is a card if it has frontmatter with a `type` in TYPES.

    Exclusion rules apply to the path relative to the vault root only.
    """
    if not path.lower().endswith(".md"):
        return False
    base = os.path.basename(path).lower()
    if base == "index.md" or base.startswith("readme") or base.startswith("目录"):
        return False
    parts = _rel_parts(path, root)
    if any(p.startswith("_") or p.startswith(".") for p in parts[:-1]):
        return False
    fm_lines, _ = split_frontmatter(text)
    if fm_lines is None:
        return False
    fm = parse_frontmatter(fm_lines)
    return str(fm.get("type", "")) in TYPES


def check_sections(body):
    errs = []
    headings = [(m.start(), m.group(1).strip())
                for m in re.finditer(r"^##\s+(.+?)\s*$", body, re.M)]
    names = [h[1] for h in headings]
    for sec in SECTIONS:
        if sec not in names:
            errs.append(("E1", "missing section: ## %s" % sec))
    present = [n for n in names if n in SECTIONS]
    if present != [s for s in SECTIONS if s in present]:
        errs.append(("E1", "sections out of order: %s" % " > ".join(present)))
    for i, (pos, name) in enumerate(headings):
        if name not in SECTIONS:
            continue
        end = headings[i + 1][0] if i + 1 < len(headings) else len(body)
        chunk = body[pos:end].split("\n", 1)[1] if "\n" in body[pos:end] else ""
        if not chunk.strip():
            errs.append(("E1", "empty section: ## %s" % name))
    return errs


def check_links(body, base_dir):
    errs = []
    m = re.search(r"^##\s+相关卡片\s*$", body, re.M)
    if not m:
        return errs
    rest = body[m.end():]
    nxt = re.search(r"^##\s+", rest, re.M)
    block = rest[:nxt.start()] if nxt else rest
    lines = [ln for ln in block.split("\n") if ln.strip()]
    for ln in lines:
        lm = LINK_RE.match(ln)
        if not lm:
            errs.append(("E1", "bad link line in 相关卡片: %s" % ln.strip()[:60]))
            continue
        target = lm.group(1).split("#")[0].strip()
        if not target:
            continue
        p = os.path.normpath(os.path.join(base_dir, target))
        if not os.path.exists(p):
            errs.append(("E2", "broken link: %s" % target))
    return errs


def validate_card(path, text):
    errs = []
    fm_lines, body = split_frontmatter(text)
    if fm_lines is None:
        return [("E1", "no frontmatter")]
    fm = parse_frontmatter(fm_lines)

    # legacy alias: okf_version (0.1) -> owcp_version (1.0)
    has_owcp_ver = fm.get("owcp_version") not in (None, "")
    has_legacy_ver = fm.get("okf_version") not in (None, "")
    if has_legacy_ver and not has_owcp_ver:
        errs.append(("E3", "legacy field okf_version: rename to owcp_version"))
        fm["owcp_version"] = fm["okf_version"]

    for k in REQUIRED:
        if k not in fm or fm[k] in ("", None, []):
            errs.append(("E1", "missing required field: %s" % k))

    t = fm.get("type")
    if t is not None and str(t) not in TYPES:
        errs.append(("E1", "type not in %s: %r" % (list(TYPES), t)))

    if isinstance(fm.get("description"), str) and len(fm["description"]) > 120:
        errs.append(("E3", "description longer than 120 chars (%d)"
                     % len(fm["description"])))

    tags = fm.get("tags")
    if tags is not None and (not isinstance(tags, list) or len(tags) == 0):
        errs.append(("E1", "tags must be a non-empty array"))

    cats = fm.get("categories")
    if cats is not None:
        if not isinstance(cats, list) or len(cats) != 2:
            errs.append(("E1", "categories must be [theme_name, theme_code]"))
        elif not THEME_RE.match(str(cats[1])):
            errs.append(("E1", "theme code must match ^[WC][0-9]+$: %r" % cats[1]))

    if "grade" in fm and str(fm["grade"]) not in GRADES:
        errs.append(("E1", "grade not in %s: %r" % (list(GRADES), fm["grade"])))

    if "citation_grade" in fm and fm["citation_grade"] is not None \
            and str(fm["citation_grade"]) not in CITATION:
        errs.append(("E1", "citation_grade not in %s: %r"
                     % (list(CITATION), fm["citation_grade"])))

    if "working_paper" in fm and fm["working_paper"] is not None \
            and not isinstance(fm["working_paper"], bool):
        errs.append(("E1", "working_paper must be true/false"))

    if "timestamp" in fm and fm["timestamp"] is not None \
            and not DATE_RE.match(str(fm["timestamp"])):
        errs.append(("E1", "timestamp must be YYYY-MM-DD: %r" % fm["timestamp"]))

    if "owcp_version" in fm and fm["owcp_version"] is not None \
            and not VER_RE.match(str(fm["owcp_version"])):
        errs.append(("E1", "owcp_version must look like 1.0: %r"
                     % fm["owcp_version"]))

    errs += check_sections(body)
    errs += check_links(body, os.path.dirname(path))
    return errs


# ---------- cli ----------

def walk(root):
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(("_", "."))]
        for f in fn:
            if f.lower().endswith(".md"):
                yield os.path.join(dp, f)


def main():
    ap = argparse.ArgumentParser(description="OWCP card validator")
    ap.add_argument("paths", nargs="+", help="vault directory or card file")
    ap.add_argument("--json", action="store_true", help="machine readable output")
    ap.add_argument("--quiet", action="store_true", help="summary only")
    args = ap.parse_args()

    targets = []
    for p in args.paths:
        if os.path.isdir(p):
            root = os.path.abspath(p)
            for fp in sorted(walk(root)):
                targets.append((fp, root))
        else:
            fp = os.path.abspath(p)
            targets.append((fp, os.path.dirname(fp)))

    report = {"cards": 0, "skipped": 0,
              "errors": {"E1": 0, "E2": 0, "E3": 0}, "items": []}
    for fp, root in targets:
        try:
            text = open(fp, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        if not is_card_candidate(fp, text, root):
            report["skipped"] += 1
            continue
        report["cards"] += 1
        errs = validate_card(fp, text)
        if errs:
            report["items"].append({
                "file": os.path.relpath(fp, root),
                "errors": [{"level": lv, "message": msg} for lv, msg in errs],
            })
            for lv, _ in errs:
                report["errors"][lv] += 1

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        if not args.quiet:
            for item in report["items"]:
                print(item["file"])
                for e in item["errors"]:
                    print("  [%s] %s" % (e["level"], e["message"]))
        print("cards: %d | skipped files: %d | E1: %d | E2: %d | E3: %d"
              % (report["cards"], report["skipped"],
                 report["errors"]["E1"], report["errors"]["E2"],
                 report["errors"]["E3"]))

    if report["cards"] == 0:
        print("error: no cards found. Check the path, or the frontmatter `type`.",
              file=sys.stderr)
        return 2
    return 1 if (report["errors"]["E1"] or report["errors"]["E2"]) else 0


if __name__ == "__main__":
    sys.exit(main())
