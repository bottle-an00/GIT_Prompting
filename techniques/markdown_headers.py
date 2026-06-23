"""기법: XML 대신 마크다운 헤더로 섹션을 구분."""

from techniques.base import TechniqueOutput


def apply(base_instruction: str, context: dict) -> TechniqueOutput:
    config_text = context["config_text"]
    prompt = (
        f"## Task\n{base_instruction}\n\n"
        f"## Data\n{config_text}"
    )
    return TechniqueOutput(prompt=prompt)
