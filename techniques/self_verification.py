"""기법: 응답을 내기 전 자체 검증을 거치도록 지시."""

from techniques.base import TechniqueOutput


def apply(base_instruction: str, context: dict) -> TechniqueOutput:
    config_text = context["config_text"]
    prompt = (
        f"{base_instruction}: {config_text}\n"
        "답을 내기 전에 출력이 유효한 JSON 형식인지, host와 port 값이 "
        "정확한지 스스로 검증한 뒤 최종 결과만 반환해줘."
    )
    return TechniqueOutput(prompt=prompt)
