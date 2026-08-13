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
