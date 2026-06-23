"""기법: assistant 응답 시작 토큰을 미리 선언해 원시 JSON만 출력하도록 강제."""

from techniques.base import TechniqueOutput


def apply(base_instruction: str, context: dict) -> TechniqueOutput:
    config_text = context["config_text"]
    prompt = (
        f"{base_instruction}: {config_text}\n"
        "어떠한 인사말이나 설명도 포함하지 말고 JSON만 반환해줘."
    )
    return TechniqueOutput(prompt=prompt, prefill='{\n  "host":')
