"""실험 채점 지표: Pass@1 판정, 토큰 가치 비율."""

import json
import re

FAIL_PENALTY_MULTIPLIER = 2


def _extract_json_object(text: str) -> dict | None:
    """응답 텍스트 안에서 첫 번째 JSON 객체를 찾아 파싱한다."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def judge_pass(response_text: str, expected: dict) -> bool:
    """응답이 유효 JSON이고 기대값과 정확히 일치하면 True."""
    parsed = _extract_json_object(response_text)
    if parsed is None:
        return False
    return parsed == expected


def token_value_ratio(input_tokens: int, passed: bool) -> int:
    """성공 시 input_tokens 그대로, 실패 시 페널티(2배) 부과."""
    if passed:
        return input_tokens
    return input_tokens * FAIL_PENALTY_MULTIPLIER
