"""보고서에서 추출한 기법별 핵심 주장과 자동 판정 기준."""

CLAIMS = {
    "xml_tags": {
        "claim_text": "XML 태그 구조화는 정보 오염을 방지해 정확도를 유지/향상시킨다",
        "check": lambda base_pr, treat_pr, base_tok, treat_tok: treat_pr >= base_pr,
    },
    "positional_bias": {
        "claim_text": "위치 편향 정렬은 긴 컨텍스트에서 지시 이행률(정확도)을 높인다",
        "check": lambda base_pr, treat_pr, base_tok, treat_tok: treat_pr >= base_pr,
    },
    "prefilling": {
        "claim_text": "Prefilling은 파싱 성공률을 높이고 불필요한 서술을 제거한다",
        "check": lambda base_pr, treat_pr, base_tok, treat_tok: treat_pr >= base_pr,
    },
    "extended_thinking": {
        "claim_text": "Extended Thinking은 추론 토큰을 늘리지만 정확도를 높인다",
        "check": lambda base_pr, treat_pr, base_tok, treat_tok: treat_pr >= base_pr and treat_tok >= base_tok,
    },
    "plan_mode": {
        "claim_text": "Plan Mode(근사)는 안전성을 높여 정확도를 유지/향상시킨다",
        "check": lambda base_pr, treat_pr, base_tok, treat_tok: treat_pr >= base_pr,
    },
    "self_verification": {
        "claim_text": "자가 검증 루프(근사)는 결함을 줄여 정확도를 높인다",
        "check": lambda base_pr, treat_pr, base_tok, treat_tok: treat_pr >= base_pr,
    },
    "few_shot": {
        "claim_text": "Few-shot 예시는 형식 준수율과 정확도를 높인다",
        "check": lambda base_pr, treat_pr, base_tok, treat_tok: treat_pr >= base_pr,
    },
    "role_prompting": {
        "claim_text": "역할 부여는 출력 품질/일관성을 높이며 토큰 비용은 거의 늘지 않는다",
        "check": lambda base_pr, treat_pr, base_tok, treat_tok: treat_pr >= base_pr,
    },
    "plain_cot": {
        "claim_text": "단순 단계별 사고 유도는 정확도를 높인다",
        "check": lambda base_pr, treat_pr, base_tok, treat_tok: treat_pr >= base_pr,
    },
    "markdown_headers": {
        "claim_text": "마크다운 헤더 구조화는 XML과 유사하게 정확도를 유지/향상시킨다",
        "check": lambda base_pr, treat_pr, base_tok, treat_tok: treat_pr >= base_pr,
    },
    "multilayer_context": {
        "claim_text": "다중 계층 컨텍스트(근사)는 규칙 일관성을 높여 정확도를 향상시킨다",
        "check": lambda base_pr, treat_pr, base_tok, treat_tok: treat_pr >= base_pr,
    },
}
