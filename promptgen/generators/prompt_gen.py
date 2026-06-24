"""선택된 프롬프팅 기법 조합 → Ollama 호출 → 최적화 프롬프트 반환."""

from promptgen.ollama_client import generate
from promptgen.techniques import get_technique


def build_system_prompt(technique_ids: list[str], workspace_context: str) -> str:
    """선택된 기법 ID 목록으로 Ollama 시스템 프롬프트를 구성한다.

    Raises:
        ValueError: technique_ids가 비어 있을 경우
    """
    if not technique_ids:
        raise ValueError("최소 1개 이상의 기법을 선택해야 합니다.")

    technique_instructions = []
    technique_names = []
    for tid in technique_ids:
        t = get_technique(tid)
        technique_instructions.append(f"- {t['name']}: {t['instruction']}")
        technique_names.append(t["name"])

    instructions_text = "\n".join(technique_instructions)
    names_text = ", ".join(technique_names)

    context_section = ""
    if workspace_context.strip():
        context_section = f"\n\n## 프로젝트 컨텍스트\n{workspace_context}\n"

    return (
        f"당신은 Claude Code 프롬프트 최적화 전문가입니다. "
        f"사용자가 제공한 원본 프롬프트에 다음 프롬프팅 기법({names_text})을 적용하여 "
        f"ClaudeCode에 입력하기 적합한 최적화 프롬프트로 재작성하세요.\n\n"
        f"## 적용할 기법 지시\n{instructions_text}"
        f"{context_section}\n\n"
        f"원본 프롬프트만 재작성하세요. 설명이나 부연 없이 최적화된 프롬프트만 출력하세요."
    )


def generate_optimized_prompt(
    model: str,
    technique_ids: list[str],
    original_prompt: str,
    workspace_context: str,
) -> str:
    """기법을 적용한 최적화 프롬프트를 생성한다."""
    system_prompt = build_system_prompt(technique_ids, workspace_context)
    return generate(model=model, system_prompt=system_prompt, user_prompt=original_prompt)
