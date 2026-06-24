"""작업 디렉토리 탐색, 파일 내용 수집, CLAUDE.md/SKILL.md 존재 여부 체크."""

import os
from dataclasses import dataclass, field

_TARGET_FILENAMES = {"README.md", "requirements.txt", "pyproject.toml", "CLAUDE.md"}
_TARGET_EXTENSIONS = {".py", ".md", ".txt", ".toml"}
_SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".venv", "venv"}
_MAX_FILE_SIZE_BYTES = 50_000
_MAX_FILES = 30


@dataclass
class WorkspaceInfo:
    root_path: str
    collected_files: dict[str, str] = field(default_factory=dict)

    def build_context_string(self) -> str:
        """수집된 파일 내용을 하나의 컨텍스트 문자열로 조합한다."""
        parts = []
        for filename, content in self.collected_files.items():
            parts.append(f"=== {filename} ===\n{content}\n")
        return "\n".join(parts)


def scan_workspace(path: str) -> WorkspaceInfo:
    """디렉토리를 탐색하여 주요 파일 내용을 수집한다.

    Raises:
        NotADirectoryError: path가 유효한 디렉토리가 아닐 경우
    """
    if not os.path.isdir(path):
        raise NotADirectoryError(f"유효하지 않은 디렉토리 경로입니다: {path}")

    info = WorkspaceInfo(root_path=path)
    file_count = 0

    for dirpath, dirnames, filenames in os.walk(path):
        dirnames[:] = [d for d in dirnames if d not in _SKIP_DIRS]

        for filename in filenames:
            if file_count >= _MAX_FILES:
                break

            _, ext = os.path.splitext(filename)
            if filename not in _TARGET_FILENAMES and ext not in _TARGET_EXTENSIONS:
                continue

            filepath = os.path.join(dirpath, filename)
            try:
                if os.path.getsize(filepath) > _MAX_FILE_SIZE_BYTES:
                    continue
                with open(filepath, encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                rel_path = os.path.relpath(filepath, path)
                info.collected_files[rel_path] = content
                file_count += 1
            except OSError:
                continue

    return info


def check_claude_files(path: str) -> dict[str, bool]:
    """CLAUDE.md와 .claude/skills/ 내 스킬 파일 존재 여부를 반환한다.

    Returns:
        {"claude_md": bool, "skill_md": bool}
    """
    claude_md_path = os.path.join(path, "CLAUDE.md")
    claude_md_exists = os.path.isfile(claude_md_path)

    skill_md_exists = False
    skills_dir = os.path.join(path, ".claude", "skills")
    if os.path.isdir(skills_dir):
        for fname in os.listdir(skills_dir):
            if fname.endswith(".md"):
                skill_md_exists = True
                break

    return {"claude_md": claude_md_exists, "skill_md": skill_md_exists}
