# 프롬프트 최적화 도구의 Claude Code Plugin 전환 및 사업설명서 설계

## 배경

전장사업팀은 현대/기아 고객요구사양서를 기반으로 견적서를 작성하고 현장 대응을 수행하는 부서다. 이 팀을 위해 기존에 시각적 GUI 앱(local LLM 기반)을 만들어 배포했으나, 다음 문제가 있었다.

- **장점**: 시각적으로 보여지기 때문에 AI 초보자에게 진입장벽이 낮다.
- **단점 1**: 회사 정책상 Claude Enterprise 계정만 쓸 수 있고 Claude API를 직접 호출할 수 없어, GPU 성능이 낮은 업무용 노트북에서 local LLM을 돌려야 했다.
- **단점 2**: Skill, CLAUDE.md 같은 Claude의 다른 기능을 전혀 활용할 수 없는 구조였다.
- **받은 피드백**: "GIT 전장사업팀의 업무와 어떤 연관성이 있는지 모르겠다", "다른 Claude 기능을 쓰기 어렵다".

이 저장소(`experiment/`, `optimizer/`, `techniques/`, `verification/`)는 위 GUI 앱과는 별개로, 여러 프롬프팅 기법의 효과를 Anthropic API로 실측 비교하기 위해 만든 실험 프레임워크다. 다만 현재 `results/`에는 `.gitkeep`만 있고 실제 실험 데이터(`results.csv`)는 없다 — 즉 `optimizer/rules.py`의 `derive_recommended_rules()`가 지금 시점에는 빈 규칙셋을 반환하는 상태다. 이 사실은 사업설명서와 Plugin 설계 모두에서 정직하게 반영해야 한다.

## 목표

1. 경영진을 설득할 수 있는 사업설명서를 마크다운으로 작성한다. "기대효과 → 향후계획"을 먼저 제시하고 근거를 뒤에 배치하는 구조로, 기존 앱의 장점은 유지하고 단점(보안 제약, 기능 제한)을 Plugin 전환으로 해소한다는 논지를 편다.
2. Claude Code Plugin을 실제로 사용자가 직접 만들어 조직 내부에 배포할 수 있는지 기술적으로 확인하고, 그 근거를 사업설명서에 포함한다.
3. 전장사업팀의 실제 업무(견적서 작성)와 직결된다고 느껴지는 최소 기능의 Plugin 프로토타입을 만든다.

## 범위 결정 사항 (브레인스토밍 과정에서 확정됨)

- 견적 대상 문서(고객요구사양서 등)는 보안 라벨/암호화가 걸려 있으므로, Plugin은 문서 내용을 절대 직접 다루지 않는다. 대신 **프롬프트 텍스트 자체를 최적화**하는 이 저장소의 `optimizer` 로직을 확장하는 방향으로 간다.
- Plugin의 Skill에는 보안 인식 가이드(실제 기밀 문구 대신 `{{요구사항_1}}` 같은 placeholder로 구조만 표현하라는 원칙)를 명시적으로 포함한다. 경영진이 우려하는 보안 이슈에 대한 정면 대응 근거가 된다.
- 배포 범위는 1차로 전장사업팀 내부 공유용으로 한정한다 (회사 전체 배포는 향후 단계).
- 기능 범위는 **A안(최소 MVP)** 으로 확정했다: 단일 프롬프트 최적화 스킬 + 슬래시 명령 1개 + 가이드 문서. 견적서 작성용 프롬프트 템플릿 라이브러리(B안에서 논의된 확장 스킬)는 이번 스코프에는 포함하지 않고, 로드맵의 Phase 3로 미룬다.
- 현재 실증 데이터가 없다는 사실을 숨기지 않는다. 보고서와 Plugin 모두에서 "검증됨"이라는 표현은 실제 데이터가 쌓인 뒤에만 쓰고, 지금은 "프레임워크·배포 체계는 준비됨, 실증은 다음 단계 과제"로 정직하게 포지셔닝한다.

## 기술 사실 확인 결과 (Claude Code 공식 문서 기준)

사업설명서의 "자체 개발/배포 가능성" 근거로 사용할 확인된 사실:

1. Anthropic이 아닌 일반 사용자/조직이 Claude Code Plugin을 직접 개발할 수 있다 (`.claude-plugin/plugin.json` 매니페스트 + skills/commands/agents/hooks 구성).
2. Anthropic의 승인이나 퍼블리싱 절차 없이 내부 배포가 가능하다 — private Git 저장소를 marketplace로 등록(`/plugin marketplace add owner/repo` 또는 self-hosted git URL)하거나, 로컬 경로 기반 marketplace로도 배포 가능하다.
3. Plugin 안에 Skill을 포함할 수 있으며, `/plugin-name:skill-name` 형식으로 네임스페이스가 자동 격리된다. CLAUDE.md는 별개 개념(메모리/정책용)으로, 조직 관리형 정책은 managed settings로 org 전체에 배포 가능하다.
4. Enterprise/Team 관리형 환경에서는 관리자가 `strictKnownMarketplaces`, `disableSideloadFlags` 등으로 제한을 걸 수 있으나 기본값은 제한 없음 — 즉 별도 관리자 승인 없이도 개인/팀 단위로 자유롭게 설치 가능한 것이 기본 상태다.
5. Claude Code는 이미 Enterprise 계정 인증을 그대로 사용하므로, Plugin 동작에 별도의 local LLM이나 자체 API 키가 필요 없다. 이것이 현재의 GPU/local LLM 문제를 근본적으로 해소하는 지점이다.

(출처: code.claude.com/docs/en/plugins.md, plugin-marketplaces.md, admin-setup.md)

## 설계

### 1. 사업설명서 (`docs/business-proposal.md`, 마크다운)

역피라미드 구조 — 기대효과·향후계획을 먼저 제시하고 근거를 뒤에 배치한다.

1. **기대효과**: (a) 보안 리스크 없이 팀 전체가 Enterprise Claude의 Skill/CLAUDE.md 기능을 실제로 활용, (b) local LLM/GPU 제약 해소, (c) 표준 프롬프트 자산을 설계·배포한 사람으로서 "AI를 지휘하는 인재" 포지셔닝
2. **향후계획 (3단계 로드맵)**:
   - Phase 1 (즉시): MVP Plugin 배포, 팀 내 시범 사용, 경영진 데모
   - Phase 2 (승인 후): 실증 실험 실행 → `results.csv` 확보 → Skill에 실제 근거 데이터 반영
   - Phase 3 (확장): 견적서 작성용 프롬프트 템플릿 스킬 등 B안 요소 추가, 팀 온보딩 표준 자료화
3. **현황 및 배경**: 기존 앱의 장단점, 실제로 받은 피드백 2가지를 그대로 인용
4. **왜 Plugin인가**: 장점 유지·단점 해소를 1:1로 대응시키는 표
5. **Plugin 상세 설계**: 아래 "2. Plugin 아키텍처" 내용을 요약해 포함
6. **기술 검증 결과**: 위 "기술 사실 확인 결과" 절 인용
7. **현재의 한계와 정직한 리스크 고지**: 실증 데이터 부재 사실 명시, Phase 2로 해소한다는 계획
8. **경영진에 요청하는 사항**: 내부 marketplace 등록 승인, Phase 2 실증을 위한 API 예산/승인 등

### 2. Plugin 아키텍처 (A안: 최소 MVP)

```
quotation-prompt-optimizer/          ← plugin 루트
├── .claude-plugin/plugin.json       ← manifest (name, version, description)
├── skills/prompt-optimizer/
│   └── SKILL.md                     ← 최적화 지침 + 보안 가이드 내장
├── commands/optimize-prompt.md      ← /optimize-prompt 슬래시 명령
└── README.md
```

- **SKILL.md**: `results/results.csv`가 존재하면 그 수치를 근거로 제시하고, 없으면 "일반 프롬프트 엔지니어링 원칙(구조화, 명확한 구분자 사용 등)"이라고 정직하게 표기한다 — 가짜 %수치를 넣지 않는다. 보안 가이드("사양서 원문 대신 `{{요구사항_1}}` 같은 placeholder로 표현하라")를 명시적으로 포함한다.
- **`/optimize-prompt`**: 사용자가 입력한 프롬프트 텍스트를 받아 SKILL.md 지침대로 재작성하고 근거를 설명해 출력한다. 기존 `optimizer/cli.py`, `optimizer/rules.py`의 로직(축약 규칙 적용 + 근거 설명 생성, 변환 불가능한 기법은 숨기지 않고 설명에 남기는 방식)을 참고해 스킬 지침에 반영한다.

### 3. 에러 처리 / 경계 조건

- 사용자가 프롬프트에 명백히 긴 원문 블록(사양서 문구로 추정되는 다량의 텍스트)을 붙여넣으면, 스킬은 이를 그대로 최적화하지 않고 placeholder로 치환할 것을 안내하는 경고를 먼저 출력한다.
- `results.csv`가 없는 현재 상태에서는 모든 근거 설명에 "일반 원칙 기반(실증 데이터 없음)"이라는 표시를 붙인다.

### 4. 테스트/데모 계획

- 비민감 샘플 프롬프트로 `/optimize-prompt` 슬래시 명령을 로컬 Claude Code 환경에서 실제로 실행해 동작을 확인한다.
- 로컬 경로 기반 marketplace(`/plugin marketplace add ./경로`)로 설치까지 시연해, "직접 개발·배포 가능"이라는 사업설명서의 주장을 실물로 증명한다.

## 다음 단계

이 설계가 승인되면 writing-plans 스킬로 넘어가 다음 두 축의 구체적인 구현 계획을 세운다.
1. `docs/business-proposal.md` 작성
2. `quotation-prompt-optimizer` Plugin 스캐폴딩 및 SKILL.md/명령 작성, 로컬 데모
