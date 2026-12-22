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
import datetime
import json
import os
import re
import sys

RULES_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "rules", "owcp-1.1.json",
)

DEFAULTS = {
    "sections": ["一句话讲透", "机制拆解", "用途与场景", "正文", "相关卡片"],
    "types": ["weapon", "concept", "case"],
    "grades": ["A", "B", "C", "D"],
    "citation_grades": ["white", "gray", "black"],
    "required_fields": [
        "type", "title", "description", "tags", "categories",
        "grade", "resource", "source_from", "timestamp", "owcp_version",
    ],
    "optional_fields": ["citation_grade", "working_paper", "refuted"],
    "theme_code_pattern": "^[WC][0-9]+$",
    "version_pattern": "^[0-9]+\\.[0-9]+$",
    "legacy_version_field": "okf_version",
}


def load_rules(path=None):
    rules = dict(DEFAULTS)
    try:
        with open(path or RULES_PATH, encoding="utf-8") as f:
            loaded = json.load(f)
        if isinstance(loaded, dict):
            rules.update(loaded)
    except (OSError, ValueError):
        pass
    return rules


RULES = load_rules()
SECTIONS = RULES["sections"]
TYPES = tuple(RULES["types"])
GRADES = tuple(RULES["grades"])
CITATION = tuple(RULES["citation_grades"])
REQUIRED = tuple(RULES["required_fields"])
LEGACY_VER = RULES.get("legacy_version_field", "okf_version")
THEME_RE = re.compile(RULES["theme_code_pattern"])
VER_RE = re.compile(RULES["version_pattern"])
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
LINK_RE = re.compile(r"^\s*[-*]\s*\[[^\]]*\]\(([^)]+)\)")
KEY_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*)$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
HEADING_RE = re.compile(r"^##\s+(.+?)\s*$")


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
    except ValueError:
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

    Returns (fields, problems). problems is a list of (level, message).
    Supported: `key: value`, `key: [a, b]`, `key:` followed by `- item` lines.
    Anything else is reported instead of being silently ignored.
    """
    fm = {}
    problems = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        m = KEY_RE.match(line)
        if not m:
            problems.append(("E3", "unparsed frontmatter line: %s" % line.strip()[:60]))
            i += 1
            continue
        key, val = m.group(1), m.group(2)
        if key in fm:
            problems.append(("E1", "duplicate key: %s" % key))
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
    return fm, problems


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
    fm, _ = parse_frontmatter(fm_lines)
    return str(fm.get("type", "")) in TYPES


def mask_code_fences(lines):
    """Blank out fenced code blocks so their content is never read as headings."""
    out = []
    in_fence = False
    for ln in lines:
        if FENCE_RE.match(ln):
            in_fence = not in_fence
            out.append("")
            continue
        out.append("" if in_fence else ln)
    return out


def check_sections(body):
    errs = []
    lines = body.split("\n")
    masked = mask_code_fences(lines)
    heads = []
    for i, ln in enumerate(masked):
        m = HEADING_RE.match(ln)
        if m:
            heads.append((i, m.group(1).strip()))
    names = [h[1] for h in heads]
    for sec in SECTIONS:
        if sec not in names:
            errs.append(("E1", "missing section: ## %s" % sec))
    present = [n for n in names if n in SECTIONS]
    if present != [s for s in SECTIONS if s in present]:
        errs.append(("E1", "sections out of order: %s" % " > ".join(present)))
    for k, (i, name) in enumerate(heads):
        if name not in SECTIONS:
            continue
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        chunk = lines[i + 1:end]
        if not any(x.strip() for x in chunk):
            errs.append(("E1", "empty section: ## %s" % name))
    return errs


def check_links(body, base_dir, root=None):
    errs = []
    body = "\n".join(mask_code_fences(body.split("\n")))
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
        if root:
            try:
                if os.path.commonpath([os.path.abspath(p), os.path.abspath(root)]) \
                        != os.path.abspath(root):
                    errs.append(("E2", "link escapes vault: %s" % target))
                    continue
            except ValueError:
                errs.append(("E2", "link escapes vault: %s" % target))
                continue
        if not os.path.exists(p):
            errs.append(("E2", "broken link: %s" % target))
    return errs


def valid_date(value):
    if not DATE_RE.match(str(value)):
        return False
    try:
        datetime.date.fromisoformat(str(value))
        return True
    except ValueError:
        return False


def validate_card(path, text, root=None):
    errs = []
    fm_lines, body = split_frontmatter(text)
    if fm_lines is None:
        return [("E1", "no frontmatter")]
    fm, problems = parse_frontmatter(fm_lines)
    errs.extend(problems)

    # legacy alias: okf_version (0.1) -> owcp_version
    has_owcp_ver = fm.get("owcp_version") not in (None, "")
    has_legacy_ver = fm.get(LEGACY_VER) not in (None, "")
    if has_legacy_ver and not has_owcp_ver:
        errs.append(("E3", "legacy field %s: rename to owcp_version" % LEGACY_VER))
        fm["owcp_version"] = fm[LEGACY_VER]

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
            errs.append(("E1", "theme code must match %s: %r"
                         % (RULES["theme_code_pattern"], cats[1])))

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
            and not valid_date(fm["timestamp"]):
        errs.append(("E1", "timestamp must be a real YYYY-MM-DD date: %r"
                     % fm["timestamp"]))

    if "owcp_version" in fm and fm["owcp_version"] is not None \
            and not VER_RE.match(str(fm["owcp_version"])):
        errs.append(("E1", "owcp_version must look like 1.1: %r"
                     % fm["owcp_version"]))

    errs += check_sections(body)
    errs += check_links(body, os.path.dirname(path), root)
    return errs


# ---------- cli ----------

def walk(root):
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(("_", "."))]
        for f in fn:
            if f.lower().endswith(".md"):
                yield os.path.join(dp, f)


def main(argv=None):
    ap = argparse.ArgumentParser(description="OWCP card validator")
    ap.add_argument("paths", nargs="+", help="vault directory or card file")
    ap.add_argument("--json", action="store_true", help="machine readable output")
    ap.add_argument("--quiet", action="store_true", help="summary only")
    args = ap.parse_args(argv)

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
        errs = validate_card(fp, text, root)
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
