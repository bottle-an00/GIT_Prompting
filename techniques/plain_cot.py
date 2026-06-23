"""기법: 단순 'step by step으로 생각하라' 지시 추가."""

from techniques.base import TechniqueOutput


def apply(base_instruction: str, context: dict) -> TechniqueOutput:
    config_text = context["config_text"]
    prompt = (
        f"{base_instruction}: {config_text}\n"
        "단계별로 차근차근 생각한 뒤 최종 JSON 결과를 반환해줘."
    )
    return TechniqueOutput(prompt=prompt)
