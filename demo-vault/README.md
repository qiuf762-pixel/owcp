# demo-vault

一个能跑的最小示例库：8 张卡，三种卡型，含 1 张反例卡、1 张缺省证据字段的历史卡。

```
demo-vault/
├─ concept/C1/
│  ├─ c_anchoring.md     锚定效应      证据字段齐全
│  ├─ c_sunk_cost.md     沉没成本      证据字段齐全
│  └─ c_framing.md       框架效应      证据字段齐全
├─ weapon/C1/
│  ├─ w_premortem.md     事前验尸
│  ├─ w_two_minute.md    两分钟起步    citation_grade: gray
│  └─ w_steelman.md      钢铁人论证
└─ case/C1/
   ├─ k_kodak.md         柯达与数码相机  refuted 有内容，是反例卡
   └─ k_concorde.md      协和效应      缺省 citation_grade 等三个字段，演示历史兼容
```

## 跑一下

```bash
python tools/validate.py demo-vault/
python tools/build_index.py demo-vault/ --out demo-vault/index.json
```

## 看什么

- `k_kodak.md` 的 `refuted` 字段写了边界。反例不是坏卡。
- `k_concorde.md` 少了 `citation_grade`、`working_paper`、`refuted` 三个字段，校验器不报错。
- 所有 `## 相关卡片` 都是相对路径，校验器会挨个确认文件存在。

## 说明

- `resource` 和 `source_from` 里的 `raw/*.md` 是演示用的虚构来源，不随仓库发布。
- 本示例库只用一个主题码：`C1` = 决策与判断。
