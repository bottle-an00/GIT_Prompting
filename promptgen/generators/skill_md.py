"""SKILL.md 파일 내용 생성."""

from promptgen.ollama_client import generate

_SYSTEM_PROMPT = """당신은 Claude Code 스킬 작성 전문가입니다.
사용자가 설명한 작업에 맞는 Claude Code 스킬(skill) 파일을 작성하세요.

스킬 파일은 다음 형식을 따릅니다:
---
name: 스킬-이름
description: 스킬을 언제 사용하는지 한 줄 설명
---

# 스킬 제목

## 목적
(이 스킬이 하는 일)

## 절차
(단계별 지시사항)

## 주의사항
(지켜야 할 규칙)

스킬 파일 내용만 출력하세요."""


def generate_skill_md(
    model: str,
    skill_description: str,
    workspace_context: str,
) -> str:
    """스킬 설명을 바탕으로 SKILL.md 내용을 생성한다."""
    user_prompt = f"스킬 설명: {skill_description}"
    if workspace_context.strip():
        user_prompt += f"\n\n프로젝트 파일 컨텍스트:\n{workspace_context}"
    return generate(model=model, system_prompt=_SYSTEM_PROMPT, user_prompt=user_prompt)
