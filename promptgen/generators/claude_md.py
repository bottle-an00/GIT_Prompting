"""CLAUDE.md 파일 내용 생성."""

from promptgen.ollama_client import generate

_SYSTEM_PROMPT = """당신은 Claude Code 전문가입니다.
프로젝트 정보를 바탕으로 Claude Code가 프로젝트를 이해하는 데 도움이 되는 CLAUDE.md 파일을 작성하세요.

CLAUDE.md는 다음 섹션을 포함해야 합니다:
- 프로젝트 개요 (1-2문장)
- 기술 스택
- 디렉토리 구조 설명
- 개발 규칙 및 컨벤션
- 실행 방법
- 테스트 방법

마크다운 형식으로 작성하세요. CLAUDE.md 파일 내용만 출력하세요."""


def generate_claude_md(
    model: str,
    project_description: str,
    workspace_context: str,
) -> str:
    """프로젝트 설명과 컨텍스트를 바탕으로 CLAUDE.md 내용을 생성한다."""
    user_prompt = f"프로젝트 설명: {project_description}"
    if workspace_context.strip():
        user_prompt += f"\n\n프로젝트 파일 컨텍스트:\n{workspace_context}"
    return generate(model=model, system_prompt=_SYSTEM_PROMPT, user_prompt=user_prompt)
