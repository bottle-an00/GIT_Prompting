from unittest.mock import MagicMock, patch

from promptgen.ollama_client import list_models, generate, OllamaConnectionError, generate_stream


def test_list_models_returns_model_names():
    mock_response = [
        MagicMock(model="llama3.2:latest"),
        MagicMock(model="mistral:latest"),
    ]
    with patch("promptgen.ollama_client.ollama.list", return_value=MagicMock(models=mock_response)):
        models = list_models()
    assert models == ["llama3.2:latest", "mistral:latest"]


def test_list_models_raises_on_connection_error():
    import pytest
    with patch("promptgen.ollama_client.ollama.list", side_effect=Exception("connection refused")):
        with pytest.raises(OllamaConnectionError):
            list_models()


def test_generate_returns_response_content():
    mock_response = MagicMock()
    mock_response.message.content = "최적화된 프롬프트 결과"
    with patch("promptgen.ollama_client.ollama.chat", return_value=mock_response):
        result = generate(model="llama3.2", system_prompt="시스템", user_prompt="유저")
    assert result == "최적화된 프롬프트 결과"


def test_generate_raises_on_connection_error():
    import pytest
    with patch("promptgen.ollama_client.ollama.chat", side_effect=Exception("timeout")):
        with pytest.raises(OllamaConnectionError):
            generate(model="llama3.2", system_prompt="s", user_prompt="u")


def test_generate_stream_yields_chunks():
    def fake_chat(**kwargs):
        chunks = ["안녕", "하세요", " 세상"]
        for c in chunks:
            mock_chunk = MagicMock()
            mock_chunk.message.content = c
            yield mock_chunk

    with patch("promptgen.ollama_client.ollama.chat", side_effect=fake_chat):
        result = list(generate_stream(model="llama3.2", system_prompt="s", user_prompt="u"))
    assert result == ["안녕", "하세요", " 세상"]


def test_generate_stream_raises_on_error():
    import pytest
    with patch("promptgen.ollama_client.ollama.chat", side_effect=Exception("fail")):
        with pytest.raises(OllamaConnectionError):
            list(generate_stream(model="llama3.2", system_prompt="s", user_prompt="u"))
