# 견적 프롬프트 최적화 Plugin + 사업설명서 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 전장사업팀 경영진을 설득할 사업설명서(`docs/business-proposal.md`)와, 실제로 동작하는 Claude Code Plugin(`quotation-prompt-optimizer`)을 로컬 마켓플레이스 형태로 만들고 설치까지 시연한다.

**Architecture:** 사업설명서는 독립된 마크다운 문서 하나. Plugin은 `plugin-marketplace/` 아래에 `.claude-plugin/marketplace.json`(카탈로그)과 `quotation-prompt-optimizer/`(실제 plugin, `.claude-plugin/plugin.json` + `skills/prompt-optimizer/SKILL.md` + `commands/optimize-prompt.md` + `README.md`)로 구성한다. Plugin은 문서 원문을 다루지 않고 프롬프트 텍스트 자체만 다루며, `results/results.csv`가 있으면 기존 `optimizer/cli.py`를 호출해 실증 데이터를 쓰고, 없으면 일반 원칙을 정직하게 표시한다.

**Tech Stack:** Markdown, JSON(plugin manifest), Claude Code Plugin/Skill/Command 규격. 기존 Python 코드(`optimizer/cli.py`, `optimizer/rules.py`)는 수정하지 않고 그대로 참조만 한다.

## Global Constraints

- 실제 사양서/고객 문서 원문은 어떤 파일에도, 어떤 예시에도 절대 포함하지 않는다 (스펙 문서 "범위 결정 사항").
- 현재 `results/results.csv`가 없으므로, 실증 데이터가 있다고 거짓으로 표기하는 문구를 어디에도 쓰지 않는다 (스펙 문서 "데이터 공백에 대한 처리").
- Plugin의 기능 범위는 A안(최소 MVP)으로 한정한다: 프롬프트 최적화 스킬 1개 + 슬래시 명령 1개. 견적서 템플릿 스킬 등 확장 기능은 이번 계획에 포함하지 않는다.
- Plugin 배포 대상은 전장사업팀 내부 공유용으로 한정한다.
- 문서/파일은 모두 한국어로 작성한다 (기존 저장소의 관례를 따름).

---

## 파일 구조

```
docs/
└── business-proposal.md                        ← Task 1

plugin-marketplace/
├── .claude-plugin/
│   └── marketplace.json                          ← Task 2
└── quotation-prompt-optimizer/
    ├── .claude-plugin/
    │   └── plugin.json                           ← Task 2
    ├── skills/
    │   └── prompt-optimizer/
    │       └── SKILL.md                          ← Task 3
    ├── commands/
    │   └── optimize-prompt.md                    ← Task 4
    └── README.md                                 ← Task 4
```

---

### Task 1: 사업설명서 작성

**Files:**
- Create: `docs/business-proposal.md`

**Interfaces:**
- Consumes: 없음 (독립 문서)
- Produces: 없음 (다른 태스크가 이 파일을 참조하지 않음)

- [ ] **Step 1: `docs/business-proposal.md` 파일을 아래 내용 그대로 작성한다**

```markdown
# 견적 프롬프트 최적화 도구의 Plugin 전환 사업설명서

## 1. 기대효과

기존에 만든 프롬프팅 도구를 Claude Code Plugin 형태로 전환하면 다음 세 가지를 동시에 얻는다.

- **보안 리스크 없이 Claude의 전체 기능 활용**: 이 Plugin은 고객요구사양서 같은 보안 문서를 전혀 다루지 않는다. 프롬프트 텍스트 자체만 다루므로, 회사 보안 정책을 그대로 지키면서도 Skill, 슬래시 명령 같은 Claude Code의 기능을 팀 전체가 쓸 수 있게 된다.
- **local LLM/GPU 제약의 근본적 해소**: Claude Code는 이미 사내 Claude Enterprise 계정 인증을 그대로 사용한다. 별도의 local LLM이나 고성능 GPU가 필요 없다.
- **"AI를 지휘하는 인재"로서의 포지셔닝**: 개인이 임의로 도구를 쓰는 것을 넘어, 팀이 함께 쓸 수 있는 프롬프트 표준 자산을 설계하고 배포하는 사람이 된다. 이 Plugin을 시작점으로, 향후 팀 전체의 AI 활용 표준을 이 사람이 주도하게 된다.

## 2. 향후계획

| 단계 | 내용 | 필요 조건 |
|---|---|---|
| Phase 1 (즉시) | `quotation-prompt-optimizer` Plugin MVP를 전장사업팀 내부에 배포하고 시범 사용, 경영진 데모 | 없음 — 지금 바로 가능 |
| Phase 2 | 실제 실험(`python -m experiment.runner`)을 실행해 `results.csv`를 확보하고, Plugin의 근거 데이터를 실증치로 교체 | Anthropic API 사용 예산/승인 |
| Phase 3 | 견적서 요구사항 정리, 근거문 초안 작성 등 업무 시나리오별 프롬프트 템플릿 스킬을 추가하고, 팀 온보딩 표준 자료로 발전 | Phase 1 시범 결과 검토 후 결정 |

## 3. 현황 및 배경

전장사업팀은 현대/기아 고객요구사양서를 바탕으로 견적서를 작성하고 현장 대응까지 수행한다. 이 업무를 돕기 위해 시각적 GUI 도구를 만들어 배포했으나, 다음과 같은 한계가 있었다.

**장점**
- 시각적으로 보여지기 때문에 AI 사용이 익숙하지 않은 사람도 진입장벽 없이 쓸 수 있었다.

**단점**
- 회사 정책상 Claude Enterprise 계정만 허용되어 Claude API를 직접 호출할 수 없었고, 이를 대신하기 위해 local LLM을 썼는데 업무용 노트북의 GPU 성능으로는 한계가 뚜렷했다.
- Skill, CLAUDE.md 같은 Claude의 다른 기능을 전혀 활용할 수 없는 구조였다.

**실제로 받은 피드백**
> "GIT 전장사업팀의 업무와 어떤 연관성이 있는지 전혀 모르겠다."
> "다른 Claude의 기능을 쓰기 어렵다."

## 4. 왜 Plugin인가

| 항목 | 기존 앱(GUI + local LLM) | Plugin 전환 후 |
|---|---|---|
| 초보자 접근성 | 시각적 UI로 진입장벽 낮음 | 슬래시 명령(`/optimize-prompt`) 하나로 동일하게 낮은 진입장벽 유지 |
| API 사용 제약 | local LLM으로 회피 → GPU 부족으로 성능 저하 | Claude Code가 Enterprise 계정 인증을 그대로 사용 → local LLM 불필요 |
| Claude 기능 활용 | Skill, CLAUDE.md 등 활용 불가능한 구조 | Plugin 자체가 Skill/슬래시 명령으로 구성되어 Claude Code 기능을 정면으로 활용 |
| 업무 연관성 | "연관성 모르겠다"는 피드백 | 전장사업팀의 견적 작성 워크플로우(요구사항 정리, 근거문 작성)에서 실제로 쓰는 프롬프트를 최적화하는 도구로 재설계 |
| 보안 | 문서를 직접 다루는 구조였는지 불명확 | 설계 단계에서부터 문서 원문을 절대 다루지 않고, 프롬프트 텍스트만 다루도록 명시적으로 제한 |

## 5. Plugin 상세 설계

`quotation-prompt-optimizer`는 다음 두 요소로 구성된 최소 기능(MVP) Plugin이다.

- **`prompt-optimizer` Skill**: 사용자가 작성한 프롬프트를 검증된 프롬프트 엔지니어링 원칙에 따라 축약하고 근거를 설명한다. 실행 전 보안 점검을 가장 먼저 수행해, 사양서 원문으로 보이는 긴 텍스트가 포함되어 있으면 최적화를 진행하지 않고 placeholder(`{{요구사항_1}}` 등)로 바꿔 다시 요청하도록 안내한다.
- **`/optimize-prompt` 슬래시 명령**: 위 Skill을 호출하는 진입점. 사용자는 `/optimize-prompt "원본 프롬프트"` 형태로 바로 사용할 수 있다.

이 두 요소는 이 저장소의 `optimizer/cli.py`, `optimizer/rules.py`에 이미 구현된 로직(실측 데이터 기반 규칙 채택, 변환 불가능한 기법도 숨기지 않고 설명)을 그대로 재사용한다. `results/results.csv`가 있으면 이 CLI를 실행해 실측 근거를 쓰고, 없으면 일반 원칙임을 명시한다.

## 6. 기술 검증 결과

Claude Code 공식 문서(plugins.md, plugin-marketplaces.md, admin-setup.md) 기준으로 다음을 확인했다.

- Anthropic이 아닌 일반 사용자/조직이 Plugin을 직접 개발할 수 있다.
- Anthropic의 승인이나 퍼블리싱 절차 없이 내부 배포가 가능하다. Private Git 저장소를 marketplace로 등록하거나, 로컬 디렉토리 경로를 marketplace로 등록해 바로 배포할 수 있다.
- Plugin 안에 Skill과 슬래시 명령을 자유롭게 포함할 수 있으며, 이름은 자동으로 namespace가 분리된다.
- Enterprise/Team 관리형 환경에서도 기본값은 제한 없음 — 관리자가 원하면 `strictKnownMarketplaces` 등으로 제한할 수 있지만, 별도 제한이 없는 한 팀 단위로 자유롭게 설치할 수 있다.
- Claude Code는 이미 Enterprise 계정 인증을 사용하므로 Plugin 동작에 별도의 local LLM이나 API 키가 필요 없다.

## 7. 현재의 한계와 정직한 리스크 고지

현재 이 저장소에는 실제 프롬프트 기법 비교 실험 데이터(`results/results.csv`)가 없다. 즉 "이 기법을 쓰면 토큰이 N% 줄어든다"는 식의 구체적인 실증 수치는 아직 확보되지 않았다. 지금 시점의 Plugin과 이 보고서는 "검증된 수치"를 제시하는 단계가 아니라, 배포 체계와 도구 자체가 준비되었다는 것을 보여주는 단계이며, 실증은 Phase 2에서 확보한다.

## 8. 경영진에 요청하는 사항

- 전장사업팀 내부 marketplace 등록 및 Plugin 시범 사용 승인
- Phase 2 실증 실험을 위한 Anthropic API 사용 예산 또는 승인
```

- [ ] **Step 2: 내용 검증**

Run: `grep -c "^## " docs/business-proposal.md`
Expected: `8` (8개 섹션 헤더가 모두 존재)

- [ ] **Step 3: Commit**

```bash
git add docs/business-proposal.md
git commit -m "docs: add business proposal for plugin conversion"
```

---

### Task 2: Plugin/마켓플레이스 매니페스트 스캐폴딩

**Files:**
- Create: `plugin-marketplace/.claude-plugin/marketplace.json`
- Create: `plugin-marketplace/quotation-prompt-optimizer/.claude-plugin/plugin.json`

**Interfaces:**
- Produces: marketplace 이름 `git-electronics-team-marketplace`, plugin 이름 `quotation-prompt-optimizer` (Task 3, 4, 5가 이 두 이름을 그대로 사용한다)

- [ ] **Step 1: 디렉토리 생성**

```bash
mkdir -p plugin-marketplace/.claude-plugin
mkdir -p plugin-marketplace/quotation-prompt-optimizer/.claude-plugin
mkdir -p plugin-marketplace/quotation-prompt-optimizer/skills/prompt-optimizer
mkdir -p plugin-marketplace/quotation-prompt-optimizer/commands
```

- [ ] **Step 2: `plugin-marketplace/.claude-plugin/marketplace.json` 작성**

```json
{
  "name": "git-electronics-team-marketplace",
  "owner": {
    "name": "전장사업팀"
  },
  "description": "전장사업팀 내부 전용 Claude Code Plugin 마켓플레이스",
  "plugins": [
    {
      "name": "quotation-prompt-optimizer",
      "source": "./quotation-prompt-optimizer",
      "description": "견적 작성 업무용 프롬프트를 검증된 원칙에 따라 최적화하는 Plugin",
      "version": "0.1.0"
    }
  ]
}
```

- [ ] **Step 3: `plugin-marketplace/quotation-prompt-optimizer/.claude-plugin/plugin.json` 작성**

```json
{
  "name": "quotation-prompt-optimizer",
  "version": "0.1.0",
  "description": "전장사업팀 견적 작성 업무를 위한 프롬프트 최적화 도구. 검증된 프롬프트 엔지니어링 기법을 적용해 프롬프트를 축약하고 근거를 설명합니다.",
  "author": {
    "name": "전장사업팀"
  }
}
```

- [ ] **Step 4: JSON 유효성 검증**

Run:
```bash
python -m json.tool plugin-marketplace/.claude-plugin/marketplace.json > /dev/null && echo "marketplace.json OK"
python -m json.tool plugin-marketplace/quotation-prompt-optimizer/.claude-plugin/plugin.json > /dev/null && echo "plugin.json OK"
```
Expected: 두 줄 모두 `OK` 출력 (JSON 문법 오류 없음)

- [ ] **Step 5: Commit**

```bash
git add plugin-marketplace/.claude-plugin/marketplace.json plugin-marketplace/quotation-prompt-optimizer/.claude-plugin/plugin.json
git commit -m "feat: scaffold quotation-prompt-optimizer plugin manifest"
```

---

### Task 3: `prompt-optimizer` Skill 작성

**Files:**
- Create: `plugin-marketplace/quotation-prompt-optimizer/skills/prompt-optimizer/SKILL.md`

**Interfaces:**
- Consumes: Task 2에서 만든 plugin 디렉토리 구조
- Produces: Skill 이름 `prompt-optimizer` (Task 4의 커맨드가 이 이름을 참조한다)

- [ ] **Step 1: `SKILL.md` 작성**

```markdown
---
description: 프롬프트를 검증된 원칙에 따라 최적화하고 근거를 설명합니다. 사용자가 프롬프트를 줄이거나 개선해달라고 요청할 때, 또는 /optimize-prompt 명령으로 호출되었을 때 사용하세요.
---

# 프롬프트 최적화 스킬

사용자가 제공한 프롬프트를 프롬프트 엔지니어링 원칙에 따라 축약하고, 그 근거를 함께 설명한다.

## 절차

### 1. 보안 점검 (가장 먼저 수행)

사용자가 제공한 프롬프트 안에 다음과 같은 내용이 포함되어 있는지 확인한다.

- 고객요구사양서, 도면, 품번, 규격 수치 등 실제 문서 원문으로 보이는 긴 텍스트 블록
- 300자를 넘는 인용문 형태의 사양/요구사항 원문

해당되는 내용이 있으면 최적화를 진행하지 않고 다음과 같이 안내한다.

> 보안 정책상 사양서 등 문서 원문을 프롬프트에 직접 포함하면 안 됩니다. 실제 문구 대신 `{{요구사항_1}}`, `{{요구사항_2}}`처럼 구조만 나타내는 placeholder로 바꿔서 다시 요청해주세요.

문제가 없으면 2단계로 진행한다.

### 2. 실증 데이터 확인

프로젝트 루트에 `results/results.csv` 파일이 존재하는지 Bash 도구로 확인한다.

```bash
ls results/results.csv
```

- 파일이 있으면: `python -m optimizer.cli "<사용자 프롬프트>"` 를 실행하고, 그 출력(축약된 프롬프트와 실측 근거)을 그대로 사용자에게 전달한다.
- 파일이 없으면: 3단계의 일반 원칙을 직접 적용한다.

### 3. 일반 원칙 적용 (실증 데이터가 없을 때)

아래 두 규칙 중 프롬프트 성격에 맞는 것을 적용한다. 각 규칙 옆에는 반드시 "일반적으로 권장되는 원칙이며, 이 프로젝트의 실증 데이터는 아직 없습니다"라고 명시한다.

- **XML 태그로 지시문 감싸기**: `<task>{원본 프롬프트}</task>`
- **마크다운 헤더로 구조화**: `## Task\n{원본 프롬프트}`

왜 그 규칙을 선택했는지 1~2문장으로 설명한다.

## 출력 형식

항상 다음 두 부분으로 답한다.

```
=== 최적화된 프롬프트 ===
(축약된 프롬프트)

=== 적용 근거 ===
(각 규칙과 근거, 실증 데이터 유무 명시)
```
```

- [ ] **Step 2: frontmatter 필드 검증**

Run: `grep -q "^description:" plugin-marketplace/quotation-prompt-optimizer/skills/prompt-optimizer/SKILL.md && echo "frontmatter OK"`
Expected: `frontmatter OK`

- [ ] **Step 3: Commit**

```bash
git add plugin-marketplace/quotation-prompt-optimizer/skills/prompt-optimizer/SKILL.md
git commit -m "feat: add prompt-optimizer skill"
```

---

### Task 4: 슬래시 명령 + README 작성

**Files:**
- Create: `plugin-marketplace/quotation-prompt-optimizer/commands/optimize-prompt.md`
- Create: `plugin-marketplace/quotation-prompt-optimizer/README.md`

**Interfaces:**
- Consumes: Task 3에서 정의한 `prompt-optimizer` Skill

- [ ] **Step 1: `commands/optimize-prompt.md` 작성**

```markdown
---
description: 프롬프트를 최적화합니다
---

사용자가 제공한 프롬프트: $ARGUMENTS

prompt-optimizer 스킬의 절차를 따라 위 프롬프트를 검토하고 최적화하라. 보안 점검을 가장 먼저 수행하고, 문제가 없으면 최적화된 프롬프트와 근거를 출력하라.
```

- [ ] **Step 2: `README.md` 작성**

```markdown
# quotation-prompt-optimizer

전장사업팀 견적 작성 업무를 위한 Claude Code Plugin. 프롬프트를 검증된 프롬프트 엔지니어링 원칙에 따라 최적화하고 근거를 설명한다.

## 설치

```bash
claude plugin marketplace add ./plugin-marketplace
claude plugin install quotation-prompt-optimizer@git-electronics-team-marketplace
```

## 사용법

```
/optimize-prompt "여기에 최적화하고 싶은 프롬프트를 입력"
```

## 보안 원칙

이 Plugin은 고객요구사양서 등 문서 원문을 절대 다루지 않는다. 프롬프트에 문서 원문으로 보이는 긴 텍스트가 포함되면 최적화를 거부하고 placeholder 사용을 안내한다.
```

- [ ] **Step 3: frontmatter 및 파일 존재 검증**

Run:
```bash
grep -q "^description:" plugin-marketplace/quotation-prompt-optimizer/commands/optimize-prompt.md && echo "command frontmatter OK"
test -f plugin-marketplace/quotation-prompt-optimizer/README.md && echo "README exists"
```
Expected: `command frontmatter OK` 와 `README exists` 두 줄 모두 출력

- [ ] **Step 4: Commit**

```bash
git add plugin-marketplace/quotation-prompt-optimizer/commands/optimize-prompt.md plugin-marketplace/quotation-prompt-optimizer/README.md
git commit -m "feat: add optimize-prompt command and plugin README"
```

---

### Task 5: 로컬 마켓플레이스 등록 및 설치 데모

**Files:**
- 없음 (검증 전용 태스크, 파일 생성 없음)

**Interfaces:**
- Consumes: Task 2~4에서 만든 `plugin-marketplace/` 전체

> **주의:** 이 태스크의 명령은 실행자의 로컬 Claude Code 설정(마켓플레이스 목록, 설치된 플러그인 목록)을 변경한다. 실행 전에 사용자에게 실행해도 되는지 확인한다.

- [ ] **Step 1: `claude` CLI 존재 확인**

Run: `claude --version`
Expected: 버전 문자열 출력 (CLI가 설치되어 있음을 확인)

- [ ] **Step 2: 사용자에게 마켓플레이스 등록 실행 여부 확인**

사용자에게 다음을 확인한다: "로컬 마켓플레이스를 등록하고 Plugin을 설치하는 시연을 지금 진행해도 될까요? 이 작업은 로컬 Claude Code 설정을 변경합니다." 승인 후 다음 단계로 진행한다.

- [ ] **Step 3: 로컬 마켓플레이스 등록**

Run: `claude plugin marketplace add ./plugin-marketplace`
Expected: `git-electronics-team-marketplace`가 마켓플레이스 목록에 추가되었다는 출력

- [ ] **Step 4: Plugin 설치**

Run: `claude plugin install quotation-prompt-optimizer@git-electronics-team-marketplace`
Expected: 설치 성공 메시지

- [ ] **Step 5: 실제 동작 데모**

새 Claude Code 세션(또는 이 세션)에서 아래 명령을 실행해 결과를 캡처한다.

```
/optimize-prompt "다음 데이터를 분석해서 요약해줘"
```

Expected: `=== 최적화된 프롬프트 ===`와 `=== 적용 근거 ===` 두 섹션이 포함된 응답. 이때 `results/results.csv`가 없으므로 근거 설명에 "이 프로젝트의 실증 데이터는 아직 없습니다"라는 문구가 포함되어야 한다.

- [ ] **Step 6: 데모 결과를 사업설명서에 반영할지 사용자에게 확인**

데모가 성공하면 사용자에게 "데모가 정상 동작했습니다. 이 결과를 `docs/business-proposal.md`의 '기술 검증 결과' 절에 캡처/설명으로 추가할까요?"라고 확인한다. 원하면 Task 1의 파일에 데모 스크린샷 또는 텍스트 출력을 추가하고 커밋한다.
