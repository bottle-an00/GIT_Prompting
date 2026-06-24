"""Ollama API 연동 — 모델 목록 조회 및 텍스트 생성."""

from typing import Generator

import ollama


class OllamaConnectionError(Exception):
    """Ollama 서버 연결 실패 또는 API 오류."""


def list_models() -> list[str]:
    """실행 중인 Ollama 서버에서 사용 가능한 모델 목록을 반환한다.

    Raises:
        OllamaConnectionError: 서버 연결 실패 시
    """
    try:
        response = ollama.list()
        return [m.model for m in response.models]
    except Exception as e:
        raise OllamaConnectionError(f"Ollama 서버에 연결할 수 없습니다: {e}") from e


def generate(model: str, system_prompt: str, user_prompt: str) -> str:
    """Ollama 모델을 호출하여 텍스트를 생성한다.

    Args:
        model: 사용할 Ollama 모델명 (예: 'llama3.2')
        system_prompt: 시스템 역할 프롬프트
        user_prompt: 사용자 입력 프롬프트

    Returns:
        생성된 텍스트 문자열

    Raises:
        OllamaConnectionError: API 호출 실패 시
    """
    try:
        response = ollama.chat(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return response.message.content
    except Exception as e:
        raise OllamaConnectionError(f"Ollama 생성 요청 실패: {e}") from e


def generate_stream(
    model: str, system_prompt: str, user_prompt: str
) -> Generator[str, None, None]:
    """Ollama 모델을 스트리밍으로 호출하여 텍스트 청크를 순차 반환한다.

    Args:
        model: 사용할 Ollama 모델명
        system_prompt: 시스템 역할 프롬프트
        user_prompt: 사용자 입력 프롬프트

    Yields:
        생성된 텍스트 청크 문자열

    Raises:
        OllamaConnectionError: API 호출 실패 시
    """
    try:
        for chunk in ollama.chat(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            stream=True,
        ):
            yield chunk.message.content
    except Exception as e:
        raise OllamaConnectionError(f"Ollama 스트리밍 요청 실패: {e}") from e
