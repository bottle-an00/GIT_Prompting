"""기법: 긴 컨텍스트(데이터)를 앞에, 지시문을 맨 뒤에 배치."""

from techniques.base import TechniqueOutput


def apply(base_instruction: str, context: dict) -> TechniqueOutput:
    config_text = context["config_text"]
    prompt = (
        f"<config_data>{config_text}</config_data>\n"
        f"<task>{base_instruction}</task>"
    )
    return TechniqueOutput(prompt=prompt)
