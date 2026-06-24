from unittest.mock import patch

from promptgen.generators.skill_md import generate_skill_md


def test_generate_skill_md_calls_ollama():
    with patch("promptgen.generators.skill_md.generate", return_value="# SKILL.md 내용") as mock_gen:
        result = generate_skill_md(
            model="llama3.2",
            skill_description="코드 리뷰 스킬",
            workspace_context="",
        )
    assert result == "# SKILL.md 내용"
    mock_gen.assert_called_once()


def test_generate_skill_md_system_prompt_mentions_skill():
    captured = {}
    def fake_generate(model, system_prompt, user_prompt):
        captured["system"] = system_prompt
        return "result"
    with patch("promptgen.generators.skill_md.generate", side_effect=fake_generate):
        generate_skill_md(
            model="llama3.2",
            skill_description="테스트",
            workspace_context="",
        )
    assert "skill" in captured["system"].lower() or "스킬" in captured["system"]
