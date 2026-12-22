# OWCP · OpenWiki Card Profile

[简体中文](README.md) | [English](README.en.md) | [繁體中文](README.zh-TW.md) | **日本語** | [한국어](README.ko.md)

> Markdown ナレッジベースのためのカード規格。フィールドは検証でき、ルールは差し替えでき、原文はあなたのもの。

1 枚のカード = YAML ヘッダ（13 フィールド）+ 5 つの固定セクション。
同梱物：仕様書、JSON Schema、依存ゼロのバリデータ、動くデモ用 Vault。

**状態**：v1.0 · 2026-12-22 · MIT License

---

## こんな悩み、ありませんか

- カードが増えるほどフィールドが増え、古いカードが新しいルールに合わない。
- AI に整理させたいが、構造を壊されそうで怖い。
- 別の AI ツールに乗り換えるたび、接続をやり直す。
- タグの同義語が増え、反例を探したくても見つからない。
- 何千件も保存したのに、実際に使えるものは数枚しかない。

この規格は、この 5 つの悩みのために作られました。

## どう解くか

| 悩み | 解決のしかた |
|---|---|
| フィールド追加で古いカードが壊れる | フィールドに不変の ID と表示順を分離。追加しても書き換え不要 |
| タグが同義語で散らかる | タグレジストリ + 別名 / 上位下位の対応 |
| AI に編集させたいが構造が壊れる | バリデータ + インデックス再構築。どのファイル・どのフィールドか特定できる |
| AI クライアントごとに接続し直す | JSON Schema 1 つ + バリデータ 1 つで、どのツールからも読める |
| 引用と推測の区別がつかない | 出典・証拠・命題・状態を 4 つのフィールドに分離 |
| AI に読ませるページを絞りたい | まず型で分類し、フィールドで絞り、最後に本文を読む |

---

## 30 秒でわかるカード

```markdown
---
type: concept
title: "アンカリング効果"
description: "最初に出た数字が、その後の判断すべての基準点になる。"
tags: ["認知バイアス", "判断"]
categories: ["意思決定", "C1"]
grade: "A"
resource: "raw/notes.md#anchoring"
source_from: "raw/notes.md"
citation_grade: "white"
working_paper: false
refuted: ""
timestamp: "2026-12-22"
owcp_version: "1.0"
---

# アンカリング効果

## 一句话讲透
...

## 机制拆解
...

## 用途与场景
...

## 正文
...

## 相关卡片
- [フレーミング効果](c_framing.md)
```

5 つの見出しは規格の一部なので中国語のままです。本文は自由に書けます。

---

## 60 秒で動かす

依存パッケージなし。Python 3.8 以上。

```bash
git clone https://github.com/qiuf762-pixel/owcp
cd owcp

# 1. デモ Vault を検証
python tools/validate.py demo-vault/

# 2. カードからインデックスを再構築（インデックスは派生物）
python tools/build_index.py demo-vault/ --out demo-vault/index.json
```

検証に失敗すると非 0 の終了コードを返し、ファイル・フィールド・ルールを 1 件ずつ表示します。

---

## リポジトリの中身

```
owcp/
├─ spec/OWCP-1.0.md        仕様：13 フィールド + 5 セクション + 証拠 3 項目
├─ schema/card.schema.json JSON Schema（draft 2020-12）
├─ tools/validate.py       依存ゼロのバリデータ
├─ tools/build_index.py    index.json を再構築
├─ demo-vault/             サンプル 8 枚（反例カード 1 枚を含む）
├─ docs/                   why / hot-swap / comparison
├─ CONTRIBUTING.md
├─ LICENSE                 MIT
└─ README.md · README.en.md · README.zh-TW.md · README.ja.md · README.ko.md
```

---

## 6 つの設計原則

1. **本文は自由、構造は統制。** 本文は自由に書けるが、フィールドとセクションには定義・型・順序・検証がある。
2. **ID は不変、表示順は可変。** フィールド ID は再利用しない。表示順はいつでも変えられる。
3. **原文が正、インデックスは派生。** 再構築できる。手で編集しない。
4. **出典・証拠・命題・状態を分ける。** 出典パスは証拠ではなく、グレードは真偽ではない。
5. **ルールは差し替え可能、ツールは決定的。** フィールド、タグ、辞書、関係、検証、ワークフローを個別に追加・停止・置換・ロールバックできる。
6. **AI が提案し、人間が決め、機械が実行する。**

---

## やらないこと

- ノートアプリではない。エディタでも、Web サイトでもない。
- RAG ではない。ベクトル DB でも、ホスト型サービスでもない。
- 評価基準ではない。どのカードを残すかは決めない。
- 「ルールを変えても移行ゼロ」は約束しない。約束するのは：**互換を優先し、移行を明示し、範囲を限定し、常にロールバックできること。**

---

## 作者

欢乐州州说人财（GitHub: [@qiuf762-pixel](https://github.com/qiuf762-pixel)）

## ライセンス

MIT。[LICENSE](LICENSE) を参照。
