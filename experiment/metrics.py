"""실험 채점 지표: Pass@1 판정, 토큰 가치 비율."""

import json

FAIL_PENALTY_MULTIPLIER = 2


def _find_balanced_json_candidates(text: str) -> list[str]:
    """텍스트에서 중괄호 균형을 맞춰 top-level `{...}` 후보 문자열을 모두 찾는다.

    정규식(`\\{.*\\}` + DOTALL)은 탐욕적으로 첫 `{`부터 마지막 `}`까지 매칭하므로,
    응답에 여러 개의 중괄호 블록(예: 검증 단계의 서술 + 최종 답변 JSON)이 있으면
    잘못된 하나의 거대한 블록으로 합쳐져 파싱이 깨진다. 이를 막기 위해 중괄호
    깊이를 직접 추적하여 서로 겹치지 않는 완결된 블록들을 모두 수집한다.
    """
    candidates = []
    depth = 0
    start = None
    for i, ch in enumerate(text):
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}":
            if depth > 0:
                depth -= 1
                if depth == 0 and start is not None:
                    candidates.append(text[start : i + 1])
                    start = None
    return candidates


def _extract_json_object(text: str) -> dict | None:
    """응답 텍스트 안에서 파싱 가능한 JSON 객체를 찾아 반환한다.

    텍스트에 여러 개의 `{...}` 블록이 있을 수 있으므로(예: 검증/추론 서술 뒤에
    최종 답변이 오는 경우), 중괄호 깊이를 추적해 모든 top-level 블록 후보를
    찾아낸 뒤, 마지막 블록부터 역순으로 시도하여 가장 먼저 유효하게 파싱되는
    JSON 객체를 반환한다. 모델은 보통 최종 답변을 응답의 뒤쪽에 작성하므로
    이 순서가 실제 정답을 우선적으로 채택한다. 동등성 비교는 `judge_pass`가
    수행하므로 여기서는 "파싱 가능한 첫 후보"를 돌려주는 것으로 충분하다.
    """
    candidates = _find_balanced_json_candidates(text)
    for candidate in reversed(candidates):
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            continue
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
