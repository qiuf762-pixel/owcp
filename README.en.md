# OWCP · OpenWiki Card Profile

[简体中文](README.md) | **English** | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [한국어](README.ko.md)

> A card format for Markdown knowledge bases: validated fields, hot-swappable rules, and your original text stays yours.

One card = YAML front matter (13 standard fields: 10 required, 3 optional) + five fixed sections.
This repo ships: the spec, a JSON Schema, a zero-dependency validator, and a runnable demo vault.

**Status**: v1.1 · 2026-12-22 · MIT License

---

## Does your knowledge base look like this?

- Cards pile up, fields keep getting added, old cards no longer fit the rules.
- You want AI to clean it up, but you are afraid it will break the structure.
- You switch to another AI tool and have to wire everything up again.
- Tags grow synonyms; you cannot find the counter-example when you need one.
- You saved thousands of notes; only a handful are good enough to use.

This project is built for these five problems.

## How it solves them

| Your pain | What this gives you |
|---|---|
| New fields break old cards | Fields have a stable identity and a separate display order. Adding a field requires no rewrite. |
| Tags drift into synonyms | A tag registry with aliases and parent/child mapping. |
| You want AI to edit, without wrecking the shape | Validator + index rebuild. It points to the exact file, field, rule. |
| Every AI client needs its own wiring | One JSON Schema + one validator; any tool can read it. |
| You cannot tell a quote from a guess | Source, evidence, claim, status are four separate fields. |
| You want AI to read only the relevant pages | Cards are typed first, filtered by fields, read last. |

---

## A card in 30 seconds

```markdown
---
type: concept
title: "Anchoring"
description: "The first number becomes the reference point for every later judgement."
tags: ["cognitive bias", "judgement"]
categories: ["Decision", "C1"]
grade: "A"
resource: "raw/notes.md#anchoring"
source_from: "raw/notes.md"
citation_grade: "white"
working_paper: false
refuted: ""
timestamp: "2026-12-22"
owcp_version: "1.1"
---

# Anchoring

## 一句话讲透
...

## 机制拆解
...

## 用途与场景
...

## 正文
...

## 相关卡片
- [Framing](c_framing.md)
```

Section headings are part of the spec and stay in Chinese. The body text is free-form.

---

## Run it in 60 seconds

No dependencies. Python 3.8+.

```bash
git clone https://github.com/qiuf762-pixel/owcp
cd owcp

# 1. validate the demo vault
python tools/validate.py demo-vault/

# 2. rebuild the index (the index is derived; never edit it by hand)
python tools/build_index.py demo-vault/ --out demo-vault/index.json
```

On failure the validator exits non-zero and prints the file, the field, and the rule.

---

## What is in the repo

```
owcp/
├─ spec/OWCP-1.1.md        the spec: 13 fields, 5 sections, 3 evidence fields
├─ schema/card.schema.json JSON Schema, draft 2020-12
├─ tools/validate.py       zero-dependency validator
├─ tools/build_index.py    rebuild index.json from cards
├─ rules/owcp-1.1.json     fields / enums / regexes (single source for the validator)
├─ tests/                  11 cases (python -m unittest discover -s tests)
├─ demo-vault/             8 sample cards, including one with a filled `refuted`
├─ docs/                   why / hot-swap / comparison
├─ INSPIRATIONS.md         sources, links, licenses
├─ CONTRIBUTING.md
├─ LICENSE                 MIT
└─ README.md · README.en.md · README.zh-TW.md · README.ja.md · README.ko.md
```

---

## Six design rules

1. **Free prose, controlled structure.** Write the body however you like; fields and sections have types, order and checks.
2. **Stable identity, reorderable display.** A field's identity code is never reused; its display order can change any time.
3. **Text is the source; the index is derived.** Rebuild it, never hand-edit it.
4. **Source, evidence, claim and status are separate.** A source path is not evidence; a grade is not a truth claim.
5. **Rules are hot-swappable; tools are deterministic.** Fields, tags, dictionaries, relations, checks and workflows can be added, disabled, replaced or rolled back on their own.
6. **AI proposes, a human decides, a machine executes.**

---

## How it relates to other projects

| Project | What it is | Relation |
|---|---|---|
| Obsidian / Logseq | Markdown note apps | Cards are plain .md; open them there |
| Open Knowledge Format | Minimal Markdown + YAML interchange format | Mappable; no field-by-field compatibility claim |
| Karpathy's LLM Wiki | LLM-maintained wiki method | It gives the method; we add structural validation |
| GraphRAG / Graphiti | Graph retrieval | They retrieve; we define what a card looks like |
| Basic Memory / Mem0 | Memory layer for AI | They treat memory as a service; we treat cards as records |

One line: **others do retrieval, we do the format.**

---

## What this is not

- Not a note-taking app, not an editor, not a website.
- Not RAG, not a vector store, not a hosted service.
- Not a scoring system. It will not tell you which card to keep.
- It does not promise "change any rule with zero migration". It promises: **prefer compatibility, make migration explicit, keep the scope bounded, always allow rollback.**

---

## What works today

| Capability | Status |
|---|---|
| 13 standard fields (10 required, 3 optional) | Shipped |
| JSON Schema (draft 2020-12) | Shipped |
| Validator (E1 structure / E2 link / E3 suggestion) | Shipped |
| Index rebuild, extension fields kept as-is | Shipped |
| 11 tests + GitHub Actions (Ubuntu / Windows) | Shipped |
| Field registry, hot-swappable modules | Planned (2.0) |
| Read-only MCP adapter (search / read / validate) | Planned |
| Graph relations and evidence edges | Planned |

The five body sections are fixed in 1.1. Hot-swap is a 2.0 goal.

---

## Roadmap

- [x] v1.1: spec + JSON Schema + validator + index + demo vault + 11 tests
- [ ] Field registry and hot-swap rule packs
- [ ] Read-only MCP adapter (search / read / validate)
- [ ] Graph layer: reference edges, evidence edges, counter-example edges
- [ ] Migration guide: Obsidian vault → OWCP

---

## Author

欢乐州州说人财 (GitHub: [@qiuf762-pixel](https://github.com/qiuf762-pixel))

## License

MIT. See [LICENSE](LICENSE).
