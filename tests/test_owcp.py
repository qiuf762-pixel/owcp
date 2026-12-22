#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OWCP test suite. Stdlib only: python -m unittest discover -s tests -v"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
sys.path.insert(0, TOOLS)

import validate as V  # noqa: E402


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

BASE = """---
type: concept
title: "{title}"
description: "一句话"
tags: ["t"]
categories: ["决策与判断", "C1"]
grade: "A"
resource: "r"
source_from: "s"
timestamp: "{ts}"
{extra}owcp_version: "1.1"
---

# {title}

## 一句话讲透

x

## 机制拆解

x

## 用途与场景

x

## 正文

{body}

## 相关卡片

{links}
"""


def make_card(title="T", ts="2026-12-22", extra="", body="x", links="- [自己](x.md)"):
    return BASE.format(title=title, ts=ts, extra=extra, body=body, links=links)


def levels(errs):
    return [e[0] for e in errs]


def messages(errs):
    return " | ".join(e[1] for e in errs)


class OwcpTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="owcp_test_")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, rel, text):
        p = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        return p

    # 1. demo vault passes, exit 0
    def test_demo_vault_passes(self):
        r = subprocess.run(
            [sys.executable, os.path.join(TOOLS, "validate.py"),
             os.path.join(ROOT, "demo-vault")],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("E1: 0", r.stdout)
        self.assertIn("E2: 0", r.stdout)

    # 2. missing required field -> E1
    def test_missing_required_field(self):
        text = make_card().replace('tags: ["t"]\n', "")
        errs = V.validate_card("x.md", text, self.tmp)
        self.assertIn("E1", levels(errs))
        self.assertIn("missing required field: tags", messages(errs))

    # 3. duplicate key -> E1
    def test_duplicate_key(self):
        text = make_card().replace('title: "T"', 'title: "T"\ntitle: "T2"')
        errs = V.validate_card("x.md", text, self.tmp)
        self.assertIn("E1", levels(errs))
        self.assertIn("duplicate key: title", messages(errs))

    # 4. impossible date -> E1
    def test_invalid_date(self):
        errs = V.validate_card("x.md", make_card(ts="2026-99-99"), self.tmp)
        self.assertIn("E1", levels(errs))
        self.assertIn("timestamp", messages(errs))

    # 5. extension field survives the index rebuild
    def test_extension_field_kept_in_index(self):
        self.write("v/c/C1/x.md",
                   make_card(extra="custom_score: 85\n"))
        out = os.path.join(self.tmp, "v", "index.json")
        r = subprocess.run(
            [sys.executable, os.path.join(TOOLS, "build_index.py"),
             os.path.join(self.tmp, "v"), "--out", out],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        data = load_json(out)
        self.assertIn(str(data["cards"][0].get("custom_score")), ("85", "85.0"))

    # 6. fenced code block is not read as headings
    def test_code_fence_is_ignored(self):
        body = "```markdown\n## 一句话讲透\n## 机制拆解\n## 相关卡片\n```"
        errs = V.validate_card("x.md", make_card(body=body), self.tmp)
        self.assertNotIn("E1", levels(errs), messages(errs))

    # 7. broken link -> E2
    def test_broken_link(self):
        p = self.write("c/C1/x.md", make_card(links="- [不存在](nope.md)"))
        with open(p, encoding="utf-8") as f:
            errs = V.validate_card(p, f.read(), self.tmp)
        self.assertIn("E2", levels(errs))
        self.assertIn("broken link", messages(errs))

    # 8. link pointing outside the vault -> E2
    def test_link_escapes_vault(self):
        vault = os.path.join(self.tmp, "vault")
        os.makedirs(os.path.join(vault, "c", "C1"), exist_ok=True)
        with open(os.path.join(self.tmp, "outside.md"), "w", encoding="utf-8") as f:
            f.write("# outside\n")
        p = os.path.join(vault, "c", "C1", "x.md")
        with open(p, "w", encoding="utf-8") as f:
            f.write(make_card(links="- [外面](../../../outside.md)"))
        with open(p, encoding="utf-8") as f:
            errs = V.validate_card(p, f.read(), vault)
        self.assertIn("E2", levels(errs))
        self.assertIn("escapes vault", messages(errs))

    # 9. legacy version field -> E3, not E1
    def test_legacy_version_alias(self):
        text = make_card().replace('owcp_version: "1.1"', 'okf_version: "0.1"')
        errs = V.validate_card("x.md", text, self.tmp)
        self.assertEqual(levels(errs).count("E1"), 0, messages(errs))
        self.assertIn("E3", levels(errs))
        self.assertIn("legacy field okf_version", messages(errs))

    # 10. rules file and JSON Schema agree
    def test_rules_match_schema(self):
        rules = load_json(os.path.join(ROOT, "rules", "owcp-1.1.json"))
        schema = load_json(os.path.join(ROOT, "schema", "card.schema.json"))
        props = schema["properties"]
        self.assertEqual(rules["types"], props["type"]["enum"])
        self.assertEqual(rules["grades"], props["grade"]["enum"])
        self.assertEqual(rules["citation_grades"], props["citation_grade"]["enum"])
        self.assertEqual(rules["required_fields"], schema["required"])

    # 11. empty directory -> exit code 2
    def test_empty_dir_exits_2(self):
        r = subprocess.run(
            [sys.executable, os.path.join(TOOLS, "validate.py"), self.tmp],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
