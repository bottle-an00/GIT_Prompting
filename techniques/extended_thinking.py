"""기법: Extended Thinking 파라미터를 활성화해 추론 과정을 거치게 함."""

from techniques.base import TechniqueOutput


def apply(base_instruction: str, context: dict) -> TechniqueOutput:
    config_text = context["config_text"]
    prompt = f"{base_instruction}: {config_text}"
    # Anthropic API 제약: thinking.budget_tokens < max_tokens 이어야 한다.
    # budget_tokens(1024) 소진 후에도 최종 JSON 답변을 생성할 여유가 필요하므로
    # max_tokens를 budget_tokens보다 충분히 크게(2048) 설정한다.
    extra_params = {
        "thinking": {"type": "enabled", "budget_tokens": 1024},
        "max_tokens": 2048,
    }
    return TechniqueOutput(prompt=prompt, extra_params=extra_params)
