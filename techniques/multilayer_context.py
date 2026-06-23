"""기법(API 근사 시뮬레이션): 프로젝트 규칙을 system 프롬프트로 분리 주입.

실제 환경의 CLAUDE.md 영구 메모리를 1단계에서는 system 파라미터로 근사한다.
"""

from techniques.base import TechniqueOutput

PROJECT_RULES = (
    "## 프로젝트 규칙\n"
    "- 항상 host는 문자열, port는 정수형으로 반환한다.\n"
    "- 결과는 순수 JSON 객체 하나여야 한다."
)


def apply(base_instruction: str, context: dict) -> TechniqueOutput:
    config_text = context["config_text"]
    prompt = f"{base_instruction}: {config_text}"
    return TechniqueOutput(prompt=prompt, system=PROJECT_RULES)
