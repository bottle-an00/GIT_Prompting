import os
import tempfile

from promptgen.workspace import (
    scan_workspace,
    check_claude_files,
    WorkspaceInfo,
)


def _make_dir(structure: dict, base: str) -> None:
    """중첩 dict로 임시 파일 구조 생성. 값이 str이면 파일 내용."""
    for name, content in structure.items():
        path = os.path.join(base, name)
        if isinstance(content, dict):
            os.makedirs(path, exist_ok=True)
            _make_dir(content, path)
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)


def test_scan_workspace_collects_readme():
    with tempfile.TemporaryDirectory() as tmpdir:
        _make_dir({"README.md": "# Test Project"}, tmpdir)
        info = scan_workspace(tmpdir)
        assert "README.md" in info.collected_files
        assert "# Test Project" in info.collected_files["README.md"]


def test_scan_workspace_invalid_path_raises():
    import pytest
    with pytest.raises(NotADirectoryError):
        scan_workspace("/nonexistent/path/abc123")


def test_check_claude_files_detects_missing():
    with tempfile.TemporaryDirectory() as tmpdir:
        result = check_claude_files(tmpdir)
        assert result["claude_md"] is False
        assert result["skill_md"] is False


def test_check_claude_files_detects_existing():
    with tempfile.TemporaryDirectory() as tmpdir:
        claude_path = os.path.join(tmpdir, "CLAUDE.md")
        with open(claude_path, "w") as f:
            f.write("# Claude config")
        skill_dir = os.path.join(tmpdir, ".claude", "skills")
        os.makedirs(skill_dir)
        with open(os.path.join(skill_dir, "my-skill.md"), "w") as f:
            f.write("# Skill")
        result = check_claude_files(tmpdir)
        assert result["claude_md"] is True
        assert result["skill_md"] is True


def test_workspace_info_build_context_string():
    with tempfile.TemporaryDirectory() as tmpdir:
        _make_dir({
            "README.md": "# My App",
            "requirements.txt": "streamlit>=1.35.0",
        }, tmpdir)
        info = scan_workspace(tmpdir)
        ctx = info.build_context_string()
        assert "README.md" in ctx
        assert "# My App" in ctx
        assert "requirements.txt" in ctx
