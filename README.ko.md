# OWCP · OpenWiki Card Profile

[简体中文](README.md) | [English](README.en.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | **한국어**

> Markdown 지식베이스를 위한 카드 규격. 필드는 검증되고, 규칙은 교체되며, 원문은 당신 것입니다.

카드 한 장 = YAML 헤더(13개 표준 필드: 필수 10 + 선택 3) + 고정된 5개 섹션.
구성: 규격 문서, JSON Schema, 의존성 없는 검증기, 실행 가능한 데모 vault.

**상태**: v1.1 · 2026-12-22 · MIT License

---

## 혹시 이런 지식베이스 아닌가요

- 카드가 늘수록 필드가 늘고, 오래된 카드가 새 규칙에 맞지 않는다.
- AI에게 정리를 맡기고 싶지만 구조가 망가질까 봐 불안하다.
- 다른 AI 도구로 옮길 때마다 연결을 다시 해야 한다.
- 태그 동의어가 넘쳐나고, 반례를 찾으려 해도 찾을 수 없다.
- 수천 개를 저장했지만 실제로 쓸 수 있는 건 몇 장뿐이다.

이 규격은 이 다섯 가지 문제를 위해 만들었습니다.

## 해결 방식

| 고민 | 해결 |
|---|---|
| 필드를 추가하면 오래된 카드가 깨진다 | 필드에 고유 ID와 표시 순서를 분리. 추가해도 다시 쓰지 않는다 |
| 태그가 동의어로 어지러워진다 | 태그 레지스트리 + 별칭 / 상하위 매핑 |
| AI에게 편집을 맡기면 구조가 깨진다 | 검증기 + 인덱스 재구축. 어떤 파일, 어떤 필드인지 집어준다 |
| AI 클라이언트마다 다시 연결해야 한다 | JSON Schema 하나 + 검증기 하나면 어떤 도구든 읽는다 |
| 인용과 추측을 구분할 수 없다 | 출처·증거·명제·상태를 네 개 필드로 분리 |
| AI가 필요한 페이지만 읽게 하고 싶다 | 먼저 유형으로 나누고, 필드로 거르고, 마지막에 본문을 읽는다 |

---

## 30초 안에 보는 카드

```markdown
---
type: concept
title: "앵커링 효과"
description: "처음 나온 숫자가 이후 모든 판단의 기준점이 된다."
tags: ["인지 편향", "판단"]
categories: ["의사결정", "C1"]
grade: "A"
resource: "raw/notes.md#anchoring"
source_from: "raw/notes.md"
citation_grade: "white"
working_paper: false
refuted: ""
timestamp: "2026-12-22"
owcp_version: "1.1"
---

# 앵커링 효과

## 一句话讲透
...

## 机制拆解
...

## 用途与场景
...

## 正文
...

## 相关卡片
- [프레이밍 효과](c_framing.md)
```

다섯 개 섹션 제목은 규격의 일부라 중국어 그대로입니다. 본문은 자유롭게 쓰면 됩니다.

---

## 60초 만에 실행

의존성 없음. Python 3.8 이상.

```bash
git clone https://github.com/qiuf762-pixel/owcp
cd owcp

# 1. 데모 vault 검증
python tools/validate.py demo-vault/

# 2. 카드에서 인덱스 재구축 (인덱스는 파생물)
python tools/build_index.py demo-vault/ --out demo-vault/index.json
```

검증에 실패하면 0이 아닌 종료 코드를 반환하고, 파일·필드·규칙을 하나씩 알려줍니다.

---

## 저장소 구성

```
owcp/
├─ spec/OWCP-1.1.md        규격: 13필드 + 5섹션 + 증거 3요소
├─ schema/card.schema.json JSON Schema (draft 2020-12)
├─ tools/validate.py       의존성 없는 검증기
├─ tools/build_index.py    index.json 재구축
├─ rules/owcp-1.1.json     필드 / 열거 / 정규식 (검증기가 여기서 읽음)
├─ tests/                  테스트 11개 (python -m unittest discover -s tests)
├─ demo-vault/             예시 카드 8장 (반례 카드 1장 포함)
├─ docs/                   why / hot-swap / comparison
├─ INSPIRATIONS.md         참고 출처, 링크, 라이선스
├─ CONTRIBUTING.md
├─ LICENSE                 MIT
└─ README.md · README.en.md · README.zh-TW.md · README.ja.md · README.ko.md
```

---

## 여섯 가지 설계 원칙

1. **본문은 자유, 구조는 통제.** 본문은 자유롭게 쓰되, 필드와 섹션은 정의·타입·순서·검증이 있다.
2. **ID는 고정, 순서는 가변.** 필드 ID는 재사용하지 않는다. 표시 순서는 언제든 바꿀 수 있다.
3. **원문이 원본, 인덱스는 파생.** 언제든 재구축한다. 손으로 편집하지 않는다.
4. **출처·증거·명제·상태를 분리.** 출처 경로는 증거가 아니고, 등급은 진위가 아니다.
5. **규칙은 교체 가능, 도구는 결정적.** 필드, 태그, 사전, 관계, 검증, 워크플로를 각각 추가·중지·교체·롤백할 수 있다.
6. **AI가 제안하고, 사람이 결정하고, 기계가 실행한다.**

---

## 하지 않는 것

- 노트 앱이 아니다. 에디터도, 웹사이트도 아니다.
- RAG가 아니다. 벡터 DB도, 호스팅 서비스도 아니다.
- 평가 기준이 아니다. 어떤 카드를 남길지는 정하지 않는다.
- "규칙을 바꿔도 마이그레이션 0"을 약속하지 않는다. 약속하는 것은: **호환 우선, 마이그레이션 명시, 범위 제한, 항상 롤백 가능.**

---

## 지금 어디까지 되나

| 기능 | 상태 |
|---|---|
| 13개 표준 필드(필수 10 + 선택 3) 카드 규격 | 구현됨 |
| JSON Schema (draft 2020-12) | 구현됨 |
| 검증기 (E1 구조 / E2 링크 / E3 제안) | 구현됨 |
| 인덱스 재구축, 확장 필드 그대로 유지 | 구현됨 |
| 테스트 11개 + GitHub Actions (Ubuntu / Windows) | 구현됨 |
| 필드 레지스트리, 모듈 핫스왑 | 계획 (2.0) |
| MCP 읽기 전용 어댑터 | 계획 |
| 그래프 관계와 증거 엣지 | 계획 |

1.1의 다섯 본문 섹션은 고정입니다. 핫스왑은 2.0 목표입니다.

---

## 저자

欢乐州州说人财 (GitHub: [@qiuf762-pixel](https://github.com/qiuf762-pixel))

## 라이선스

MIT. [LICENSE](LICENSE) 참조.
