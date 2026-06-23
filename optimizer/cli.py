"""사용법: python -m optimizer.cli "원본 프롬프트"

검증된 규칙(rules.py)을 적용해 프롬프트를 축약하고 근거를 설명한다.
"""

import sys

from optimizer.rules import derive_recommended_rules

TRANSFORMERS = {
    "xml_tags": lambda prompt: f"<task>{prompt}</task>",
    "markdown_headers": lambda prompt: f"## Task\n{prompt}",
}


def optimize_prompt(original_prompt: str, rules: dict) -> tuple[str, str]:
    """검증된 규칙을 순차 적용해 (축약 프롬프트, 적용 근거 설명)을 반환한다."""
    optimized = original_prompt
    explanation_lines = []

    for technique_name, stats in rules.items():
        transformer = TRANSFORMERS.get(technique_name)
        if transformer is None:
            explanation_lines.append(
                f"- {technique_name}는 실험상 효과적이지만(토큰 {stats['token_savings_pct']}% 절감, "
                f"Pass@1 변화 {stats['pass_rate_delta']:+.3f}) 시스템 프롬프트/API 파라미터 방식이라 "
                "텍스트 재작성으로 표현할 수 없습니다. 직접 적용 시 system 파라미터나 API 옵션에 "
                "해당 기법을 반영하는 방식을 참고하세요."
            )
            continue
        optimized = transformer(optimized)
        explanation_lines.append(
            f"- {technique_name} 적용: 실험 결과 토큰 {stats['token_savings_pct']}% 절감, "
            f"Pass@1 변화 {stats['pass_rate_delta']:+.3f}"
        )

    explanation = "\n".join(explanation_lines) if explanation_lines else "적용 가능한 검증된 규칙이 없습니다."
    return optimized, explanation


def main() -> None:
    if len(sys.argv) < 2:
        print('사용법: python -m optimizer.cli "원본 프롬프트"')
        return

    original_prompt = sys.argv[1]
    rules = derive_recommended_rules("results/results.csv")
    optimized, explanation = optimize_prompt(original_prompt, rules)

    print("=== 축약된 프롬프트 ===")
    print(optimized)
    print()
    print("=== 적용된 규칙과 실험 근거 ===")
    print(explanation)


if __name__ == "__main__":
    main()
