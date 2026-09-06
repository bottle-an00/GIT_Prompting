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
