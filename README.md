# OWCP · OpenWiki Card Profile

**简体中文** | [English](README.en.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [한국어](README.ko.md)

> 给 Markdown 知识库用的卡片规范：结构可校验，规则可热插拔，原文永远是你的。

一张卡 = 一段 YAML 头（13 个标准字段：10 必填 + 3 选填）+ 五节正文。
配套：一份规范 + 一份 JSON Schema + 一个零依赖校验器 + 一个能跑的 demo 库。

**状态**：v1.1 · 2026-12-22 · MIT License

---

## 你的知识库是不是也这样

- 卡片越写越多，字段越加越乱，老卡对不上新规则。
- 想让 AI 帮你整理，又怕它把结构改坏。
- 换一个 AI 工具，就要重新接一遍。
- 标签同义词一大堆，想找反例找不到。
- 存了几千条，敢拿去用的没几条。

这套东西就是给这五个麻烦准备的。

## 它怎么解

| 你的苦恼 | 这套东西怎么接 |
|---|---|
| 字段越加越多，老卡全对不上 | 字段有身份码和排序号，加字段不重写旧卡 |
| 标签越用越乱，同义词一堆 | 标签注册表 + 别名 / 上下位映射 |
| 想让 AI 改，又怕它改坏结构 | 校验器 + 索引重建，坏在哪一行能指出来 |
| 换个 AI 客户端，又得重新接一遍 | 一个 JSON Schema + 一个校验器，任何工具都能接 |
| 分不清哪个字是引用、哪个字是脑补 | 来源、证据、命题、状态拆成四个字段 |
| 想让 AI 只看到该看的那几页 | 先按类型分卡，再按字段筛，最后才读正文 |

---

## 30 秒看懂

```markdown
---
type: concept
title: "锚定效应"
description: "先出现的数字会变成后面所有判断的参照点，哪怕它跟事实无关。"
tags: ["认知偏误", "判断"]
categories: ["决策与判断", "C1"]
grade: "A"
resource: "raw/thinking-notes.md#锚定"
source_from: "raw/thinking-notes.md"
citation_grade: "white"
working_paper: false
refuted: ""
timestamp: "2026-12-22"
owcp_version: "1.1"
---

# 锚定效应

## 一句话讲透
先出现的数字会变成参照点。

## 机制拆解
第一个报价不是信息。它是坐标。

## 用途与场景
谈判、定价、面试。

## 正文
（正文是自由叙述区，写成什么样都行。）

## 相关卡片
- [框架效应](c_framing.md)
```

---

## 60 秒跑起来

零依赖，Python 3.8 以上就行，不需要装任何包。

```bash
git clone https://github.com/qiuf762-pixel/owcp
cd owcp

# 1. 校验 demo 库
python tools/validate.py demo-vault/

# 2. 从卡片重建索引（索引是派生物，永远可以重算）
python tools/build_index.py demo-vault/ --out demo-vault/index.json
```

校验失败会返回非 0 退出码，并逐条告诉你是哪个文件、哪个字段、哪条规则。

---

## 仓库里有什么

```
owcp/
├─ spec/
│  ├─ OWCP-1.1.md          规范正文（13 字段 + 五节 + 证据三要素）
│  └─ CHANGELOG.md
├─ schema/
│  └─ card.schema.json     JSON Schema（draft 2020-12）
├─ tools/
│  ├─ validate.py          零依赖校验器
│  └─ build_index.py       从卡片重建 index.json
├─ rules/owcp-1.1.json     字段 / 枚举 / 正则（校验器从这里读）
├─ tests/                  11 条用例（python -m unittest discover -s tests）
├─ demo-vault/             可跑的示例库（8 张卡，含 1 张反例卡）
├─ docs/
│  ├─ WHY.md               为什么是这套结构
│  ├─ HOTSWAP.md           热插拔的 8 个动作 + 固定内核
│  └─ COMPARE.md           和 Obsidian / Logseq / OKF / llm-wiki / GraphRAG 的关系
├─ INSPIRATIONS.md         借鉴来源、地址、许可
├─ CONTRIBUTING.md
├─ LICENSE                 MIT
└─ README.md               简体中文 / English / 繁體中文 / 日本語 / 한국어
```

---

## 六条设计原则

1. **正文自由，结构受控。** 正文想怎么写怎么写，字段和区块必须有定义、有类型、有位置、有校验。
2. **身份稳定，顺序可变。** 字段的身份码永不复用；显示顺序随时可改。
3. **原文为本，索引可重建。** 卡片是内容真源，`index.json` 是派生物，随时能重算，不允许手改。
4. **来源、证据、命题、状态分开。** 来源路径不等于证据，内容等级不等于事实可信度。
5. **规则热插拔，工具机械化。** 结构、字段、标签、词典、关系、校验、工作流都能单独加、停、换、回滚。
6. **AI 提议，人类裁决，机械执行。** 模型可以提案，落盘交给确定性脚本，出问题能回滚。

---

## 和别的工具什么关系

| 项目 | 它是什么 | 和它的关系 |
|---|---|---|
| Obsidian / Logseq | Markdown 笔记软件 | 卡就是普通 .md，用它们打开就能读 |
| 公开的 Open Knowledge Format | 最小化的 Markdown + YAML 交换格式 | 可映射，不做逐字段兼容声明 |
| Karpathy 的 LLM Wiki | 用 LLM 增量维护一个 wiki | 它给方法，我们给结构校验 |
| GraphRAG / Graphiti | 图检索 | 它们管检索，我们管卡片长什么样 |
| Basic Memory / Mem0 | 给 AI 的记忆层 | 它们把记忆当服务，我们把卡片当档案 |

一句话：**别人做读取，我们做格式。**

---

## 明确不做什么

- 不做笔记软件，不做编辑器，不做网站。
- 不做 RAG，不做向量库，不做托管服务。
- 不做评分标准，不做内容判断，不告诉你哪张卡该留哪张该删。
- 不承诺「规则怎么改都不用迁移」。承诺的是：**优先兼容、迁移显式、范围可控、可回滚。**

---

## 现在能用到什么程度

| 能力 | 状态 |
|---|---|
| 13 个标准字段（10 必填 + 3 选填）的卡片规范 | 已实现 |
| JSON Schema（draft 2020-12） | 已实现 |
| 校验器（E1 结构 / E2 引用 / E3 建议） | 已实现 |
| 索引重建，扩展字段原样保留 | 已实现 |
| 11 条测试 + GitHub Actions（Ubuntu / Windows） | 已实现 |
| 字段注册中心、模块热插拔 | 计划中（2.0） |
| MCP 只读适配（搜索 / 读取 / 校验） | 计划中 |
| 图谱关系与证据边 | 计划中 |

1.1 的五个正文章节是固定的，不能热替换。热插拔是 2.0 的目标。

---

## 路线

- [x] v1.1 规范 + JSON Schema + 校验器 + 索引 + demo 库 + 11 条测试
- [ ] 字段注册表与热插拔规则包
- [ ] MCP 只读适配（搜索 / 读取 / 校验）
- [ ] 图谱层：引用边、证据边、反例边
- [ ] 迁移指南：Obsidian vault → OWCP

---

## 作者

欢乐州州说人财（GitHub: [@qiuf762-pixel](https://github.com/qiuf762-pixel)）

## 许可

MIT，见 [LICENSE](LICENSE)。
