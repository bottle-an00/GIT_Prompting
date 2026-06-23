"""기법(API 근사 시뮬레이션): 답변 전 계획을 먼저 세우도록 지시.

실제 Claude Code의 Plan Mode는 읽기 전용 분리 실행이지만, 단일 API 호출
환경에서는 "먼저 계획을 세우고 그다음 결과를 내라"는 지시문으로 근사한다.
"""

from techniques.base import TechniqueOutput


def apply(base_instruction: str, context: dict) -> TechniqueOutput:
    config_text = context["config_text"]
    prompt = (
        f"{base_instruction}: {config_text}\n"
        "먼저 어떻게 추출할지 계획을 한 문장으로 세운 뒤, "
        "그 계획에 따라 최종 JSON 결과를 반환해줘."
    )
    return TechniqueOutput(prompt=prompt)
