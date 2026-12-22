# INSPIRATIONS

OWCP 不是凭空发明的。下面写清楚它借了谁的骨、借了什么、原项目在哪、什么许可。

## 借鉴清单

| 来源 | 借了什么 | 原项目 | 许可 |
|---|---|---|---|
| Open Knowledge Format | Markdown + YAML front matter 的最小交换格式；"格式不管工具" 的取向 | https://github.com/open-knowledge-format/open-knowledge-format | 见原仓库 |
| Karpathy 的 LLM Wiki | 用 LLM 增量维护一个持久 wiki 的方法；原始材料只读、wiki 由模型维护的分层 | https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f | 见原 gist |
| Zettelkasten（卡片盒） | 一卡一义、卡间链接、原子化 | https://zettelkasten.de/ | 方法，社区共有 |
| JSON Schema | 用 schema 描述字段、类型、枚举、必填 | https://json-schema.org/ | 规范，CC BY 4.0 |
| Schema Registry 的通用做法 | 字段是数据不是代码；字段身份与显示顺序分离 | 常见软件工程实践 | 无单一来源 |
| Obsidian / Logseq | Markdown + YAML front matter 的日常用法约定 | https://obsidian.md/ · https://logseq.com/ | 应用，各有许可 |
| 作者的 OpenWiki 知识卡实践 | 13 字段、五节正文、证据三要素，来自作者 2026 年的 OpenWiki 卡片库（`owcp_version: "0.1"` 时代） | 未公开 | 作者自有 |

## 不来自任何单一项目的东西

- 字段身份码与排序号分离的具体规则；
- 五节正文的顺序与结构校验；
- `citation_grade` / `working_paper` / `refuted` 三要素的拆分；
- 「索引可重建，不允许手改」这条硬规则；
- 热插拔的 8 个动作与 5 条验收（目前是规则说明，未实现为程序）。

## 代码

`tools/validate.py` 与 `tools/build_index.py` 是独立写的轻量实现，没有复制任何上游项目的代码。
用到的都是通用做法：正则、JSON、`os.walk`、`argparse`。

## 如果漏了谁

开 issue 说一声，补上。
