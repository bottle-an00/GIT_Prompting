from unittest.mock import patch

from promptgen.generators.prompt_gen import build_system_prompt, generate_optimized_prompt


def test_build_system_prompt_single_technique():
    system = build_system_prompt(["few_shot"], workspace_context="")
    assert "Few-shot" in system or "few_shot" in system.lower()
    assert "재작성" in system


def test_build_system_prompt_multiple_techniques():
    system = build_system_prompt(["few_shot", "xml_tags"], workspace_context="")
    assert "Few-shot" in system or "few_shot" in system.lower()
    assert "XML" in system


def test_build_system_prompt_includes_workspace_context():
    system = build_system_prompt(["few_shot"], workspace_context="# My Project\n테스트 프로젝트입니다.")
    assert "My Project" in system


def test_build_system_prompt_empty_techniques_raises():
    import pytest
    with pytest.raises(ValueError):
        build_system_prompt([], workspace_context="")


def test_generate_optimized_prompt_calls_ollama():
    with patch("promptgen.generators.prompt_gen.generate", return_value="최적화된 결과") as mock_gen:
        result = generate_optimized_prompt(
            model="llama3.2",
            technique_ids=["few_shot"],
            original_prompt="코드를 리팩터링해줘",
            workspace_context="",
        )
    assert result == "최적화된 결과"
    mock_gen.assert_called_once()
