"""기법: XML 태그로 지시문과 데이터를 물리적으로 분리."""

from techniques.base import TechniqueOutput


def apply(base_instruction: str, context: dict) -> TechniqueOutput:
    config_text = context["config_text"]
    prompt = (
        f"<task>{base_instruction}</task>\n"
        f"<data>{config_text}</data>"
    )
    return TechniqueOutput(prompt=prompt)
