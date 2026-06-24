from unittest.mock import patch

from promptgen.generators.claude_md import generate_claude_md


def test_generate_claude_md_calls_ollama():
    with patch("promptgen.generators.claude_md.generate", return_value="# CLAUDE.md 내용") as mock_gen:
        result = generate_claude_md(
            model="llama3.2",
            project_description="Python 웹 앱",
            workspace_context="# README\n테스트 프로젝트",
        )
    assert result == "# CLAUDE.md 내용"
    mock_gen.assert_called_once()


def test_generate_claude_md_system_prompt_mentions_claude():
    captured = {}
    def fake_generate(model, system_prompt, user_prompt):
        captured["system"] = system_prompt
        return "result"
    with patch("promptgen.generators.claude_md.generate", side_effect=fake_generate):
        generate_claude_md(
            model="llama3.2",
            project_description="테스트",
            workspace_context="",
        )
    assert "CLAUDE.md" in captured["system"]
