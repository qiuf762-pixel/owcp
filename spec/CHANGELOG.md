# Changelog

## 1.0 (2026-12-22)

- 第一版：13 个字段、五节正文、证据三要素。
- `schema/card.schema.json`（JSON Schema draft 2020-12）。
- 零依赖校验器 `tools/validate.py`（E1 结构 / E2 引用 / E3 建议）。
- 索引重建 `tools/build_index.py`。
- demo 库 8 张卡（含 1 张反例卡，1 张缺省证据字段的历史卡）。
- 热插拔 8 动作与 5 条验收。

### 终审修订

- 版本字段由 `okf_version: "0.1"` 改为 `owcp_version: "1.0"`；校验器仍读旧字段，并给 E3 提示。
- 校验器：排除规则只看相对路径（修复含点号目录时整库被跳过）；支持块状数组；`null` 按未设置处理；0 张卡时报错并退出 2。
- 规范：`tags` 至少 1 个；`description` 超 120 字只给 E3 警告；补主题码规则 `^[WC][0-9]+$`；补 `grade` 与 `citation_grade` 的取值判据；补 YAML 写法子集。
- demo：统一主题名（C1 = 决策与判断）；补 `raw/` 为虚构来源的说明。
