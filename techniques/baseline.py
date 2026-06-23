"""대조군: 아무 기법도 적용하지 않은 원본 프롬프트."""

from techniques.base import TechniqueOutput


def apply(base_instruction: str, context: dict) -> TechniqueOutput:
    config_text = context["config_text"]
    prompt = f"{base_instruction}: {config_text}"
    return TechniqueOutput(prompt=prompt)
