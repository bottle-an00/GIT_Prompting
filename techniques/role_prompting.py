"""기법: system 프롬프트로 전문가 역할을 부여."""

from techniques.base import TechniqueOutput


def apply(base_instruction: str, context: dict) -> TechniqueOutput:
    config_text = context["config_text"]
    prompt = f"{base_instruction}: {config_text}"
    system = (
        "당신은 설정 파일 파싱을 전문으로 하는 시니어 DevOps 엔지니어입니다. "
        "다양한 설정 포맷에서 정확히 값을 추출하는 데 능숙합니다."
    )
    return TechniqueOutput(prompt=prompt, system=system)
