"""기법: Extended Thinking 파라미터를 활성화해 추론 과정을 거치게 함."""

from techniques.base import TechniqueOutput


def apply(base_instruction: str, context: dict) -> TechniqueOutput:
    config_text = context["config_text"]
    prompt = f"{base_instruction}: {config_text}"
    extra_params = {"thinking": {"type": "enabled", "budget_tokens": 1024}}
    return TechniqueOutput(prompt=prompt, extra_params=extra_params)
