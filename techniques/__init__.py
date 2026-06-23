"""11개 프롬프팅 기법 + baseline 레지스트리."""

from techniques import (
    baseline,
    xml_tags,
    positional_bias,
    prefilling,
    extended_thinking,
    plan_mode,
    self_verification,
    few_shot,
    role_prompting,
    plain_cot,
    markdown_headers,
    multilayer_context,
)

TECHNIQUES = {
    "baseline": baseline.apply,
    "xml_tags": xml_tags.apply,
    "positional_bias": positional_bias.apply,
    "prefilling": prefilling.apply,
    "extended_thinking": extended_thinking.apply,
    "plan_mode": plan_mode.apply,
    "self_verification": self_verification.apply,
    "few_shot": few_shot.apply,
    "role_prompting": role_prompting.apply,
    "plain_cot": plain_cot.apply,
    "markdown_headers": markdown_headers.apply,
    "multilayer_context": multilayer_context.apply,
}
