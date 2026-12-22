# OWCP · OpenWiki Card Profile

[简体中文](README.md) | [English](README.en.md) | **繁體中文** | [日本語](README.ja.md) | [한국어](README.ko.md)

> 給 Markdown 知識庫用的卡片規範：欄位可驗證，規則可熱插拔，原文永遠是你的。

一張卡 = 一段 YAML 頭（13 個標準欄位：10 必填 + 3 選填）+ 五節正文。
附帶：一份規範 + 一份 JSON Schema + 一個零依賴驗證器 + 一個可執行的 demo 庫。

**狀態**：v1.1 · 2026-12-22 · MIT License

---

## 你的知識庫是不是也這樣

- 卡片越寫越多，欄位越加越亂，舊卡對不上新規則。
- 想讓 AI 幫你整理，又怕它把結構改壞。
- 換一個 AI 工具，就要重新接一遍。
- 標籤同義詞一大堆，想找反例找不到。
- 存了幾千條，敢拿去用的沒幾條。

這套東西就是為這五個麻煩準備的。

## 它怎麼解

| 你的苦惱 | 這套東西怎麼接 |
|---|---|
| 欄位越加越多，舊卡全對不上 | 欄位有身分碼和排序號，加欄位不重寫舊卡 |
| 標籤越用越亂，同義詞一堆 | 標籤登錄表 + 別名 / 上下位對映 |
| 想讓 AI 改，又怕它改壞結構 | 驗證器 + 索引重建，錯在哪一行能指出來 |
| 換個 AI 用戶端，又得重新接一遍 | 一個 JSON Schema + 一個驗證器，任何工具都能接 |
| 分不清哪個字是引用、哪個字是腦補 | 來源、證據、命題、狀態拆成四個欄位 |
| 想讓 AI 只看到該看的那幾頁 | 先按類型分卡，再按欄位篩，最後才讀正文 |

---

## 30 秒看懂

```markdown
---
type: concept
title: "錨定效應"
description: "先出現的數字會變成後面所有判斷的參照點，哪怕它跟事實無關。"
tags: ["認知偏誤", "判斷"]
categories: ["決策與判斷", "C1"]
grade: "A"
resource: "raw/thinking-notes.md#錨定"
source_from: "raw/thinking-notes.md"
citation_grade: "white"
working_paper: false
refuted: ""
timestamp: "2026-12-22"
owcp_version: "1.1"
---

# 錨定效應

## 一句话讲透
先出現的數字會變成參照點。

## 机制拆解
第一個報價不是資訊。它是座標。

## 用途与场景
談判、定價、面試。

## 正文
（正文是自由敘述區，寫成什麼樣都行。）

## 相关卡片
- [框架效應](c_framing.md)
```

五個節標題是規範的一部分，保留中文原樣。正文內容自由。

---

## 60 秒跑起來

零依賴，Python 3.8 以上即可，不需要安裝任何套件。

```bash
git clone https://github.com/qiuf762-pixel/owcp
cd owcp

# 1. 驗證 demo 庫
python tools/validate.py demo-vault/

# 2. 從卡片重建索引（索引是衍生物，永遠可以重算）
python tools/build_index.py demo-vault/ --out demo-vault/index.json
```

驗證失敗會回傳非 0 結束碼，並逐條告訴你是哪個檔案、哪個欄位、哪條規則。

---

## 倉庫裡有什麼

```
owcp/
├─ spec/OWCP-1.1.md        規範正文：13 欄位 + 五節 + 證據三要素
├─ schema/card.schema.json JSON Schema（draft 2020-12）
├─ tools/validate.py       零依賴驗證器
├─ tools/build_index.py    從卡片重建 index.json
├─ rules/owcp-1.1.json     欄位 / 列舉 / 正則（驗證器從這裡讀）
├─ tests/                  11 條測試（python -m unittest discover -s tests）
├─ demo-vault/             8 張範例卡，含 1 張反例卡
├─ docs/                   why / hot-swap / comparison
├─ INSPIRATIONS.md         借鑑來源、網址、授權
├─ CONTRIBUTING.md
├─ LICENSE                 MIT
└─ README.md · README.en.md · README.zh-TW.md · README.ja.md · README.ko.md
```

---

## 六條設計原則

1. **正文自由，結構受控。** 正文想怎麼寫就怎麼寫，欄位與區塊必須有定義、有類型、有位置、有驗證。
2. **身分穩定，順序可變。** 欄位的身分碼永不重用；顯示順序隨時可改。
3. **原文為本，索引可重建。** 卡片是內容真源，`index.json` 是衍生物，隨時能重算，不允許手改。
4. **來源、證據、命題、狀態分開。** 來源路徑不等於證據，內容等級不等於事實可信度。
5. **規則熱插拔，工具機械化。** 結構、欄位、標籤、詞典、關係、驗證、工作流都能單獨加、停、換、回滾。
6. **AI 提議，人類裁決，機械執行。**

---

## 明確不做什麼

- 不做筆記軟體，不做編輯器，不做網站。
- 不做 RAG，不做向量庫，不做託管服務。
- 不做評分標準，不做內容判斷，不告訴你哪張卡該留哪張該刪。
- 不承諾「規則怎麼改都不用遷移」。承諾的是：**優先相容、遷移顯式、範圍可控、可回滾。**

---

## 現在能用到什麼程度

| 能力 | 狀態 |
|---|---|
| 13 個標準欄位（10 必填 + 3 選填）的卡片規範 | 已實作 |
| JSON Schema（draft 2020-12） | 已實作 |
| 驗證器（E1 結構 / E2 引用 / E3 建議） | 已實作 |
| 索引重建，擴充欄位原樣保留 | 已實作 |
| 11 條測試 + GitHub Actions（Ubuntu / Windows） | 已實作 |
| 欄位登錄中心、模組熱插拔 | 規劃中（2.0） |
| MCP 唯讀介面 | 規劃中 |
| 圖譜關係與證據邊 | 規劃中 |

1.1 的五個正文章節是固定的。熱插拔是 2.0 的目標。

---

## 作者

歡樂州州說人財（GitHub: [@qiuf762-pixel](https://github.com/qiuf762-pixel)）

## 許可

MIT，見 [LICENSE](LICENSE)。
