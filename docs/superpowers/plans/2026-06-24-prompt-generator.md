# 자동 프롬프트 생성 툴 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ollama API를 사용하여 11개 프롬프팅 기법을 버튼으로 선택하고, 선택한 기법이 적용된 ClaudeCode 프롬프트를 자동 생성하는 Streamlit 웹 앱을 구축한다.

**Architecture:** `promptgen/` 패키지를 신규 생성한다. `workspace.py`가 작업 디렉토리를 탐색해 파일 컨텍스트를 수집하고, `techniques.py`가 11개 기법의 메타데이터와 Ollama 지시 프롬프트를 정의하며, `generators/`가 각 산출물 생성 로직을 담당한다. `app.py`는 Streamlit UI를 렌더링하고 session_state로 상태를 관리한다.

**Tech Stack:** Python 3.11+, Streamlit 1.35+, ollama 0.2+ (Python SDK), pytest

---

## 파일 구조

| 파일 | 역할 | 신규/수정 |
|------|------|-----------|
| `promptgen/__init__.py` | 패키지 초기화 | 신규 |
| `promptgen/techniques.py` | 11개 기법 메타데이터 + Ollama 지시 프롬프트 | 신규 |
| `promptgen/workspace.py` | 디렉토리 탐색, 파일 수집, CLAUDE.md/SKILL.md 존재 체크 | 신규 |
| `promptgen/ollama_client.py` | Ollama API 호출, 모델 목록 조회 | 신규 |
| `promptgen/generators/__init__.py` | 패키지 초기화 | 신규 |
| `promptgen/generators/prompt_gen.py` | 기법 조합 → Ollama 호출 → 최적화 프롬프트 반환 | 신규 |
| `promptgen/generators/claude_md.py` | CLAUDE.md 내용 생성 | 신규 |
| `promptgen/generators/skill_md.py` | SKILL.md 내용 생성 | 신규 |
| `promptgen/app.py` | Streamlit 메인 앱 | 신규 |
| `tests/promptgen/test_techniques.py` | techniques.py 단위 테스트 | 신규 |
| `tests/promptgen/test_workspace.py` | workspace.py 단위 테스트 | 신규 |
| `tests/promptgen/test_ollama_client.py` | ollama_client.py 단위 테스트 | 신규 |
| `tests/promptgen/test_prompt_gen.py` | prompt_gen.py 단위 테스트 | 신규 |
| `tests/promptgen/test_claude_md.py` | claude_md.py 단위 테스트 | 신규 |
| `tests/promptgen/test_skill_md.py` | skill_md.py 단위 테스트 | 신규 |
| `requirements.txt` | streamlit, ollama 패키지 추가 | 수정 |

---

## Task 1: 패키지 골격 및 의존성 설정

**Files:**
- Create: `promptgen/__init__.py`
- Create: `promptgen/generators/__init__.py`
- Create: `tests/promptgen/__init__.py`
- Modify: `requirements.txt`

- [ ] **Step 1: requirements.txt에 의존성 추가**

```
anthropic>=0.40.0
python-dotenv>=1.0.0
tabulate>=0.9.0
pytest>=8.0.0
streamlit>=1.35.0
ollama>=0.2.0
```

- [ ] **Step 2: 패키지 디렉토리 및 `__init__.py` 생성**

`promptgen/__init__.py` 내용:
```python
```

`promptgen/generators/__init__.py` 내용:
```python
```

`tests/promptgen/__init__.py` 내용:
```python
```

- [ ] **Step 3: 의존성 설치 확인**

```bash
pip install streamlit ollama
```

Expected: 설치 완료 메시지, 에러 없음

- [ ] **Step 4: 커밋**

```bash
git add requirements.txt promptgen/ tests/promptgen/
git commit -m "chore: scaffold promptgen package and add streamlit/ollama deps"
```

---

## Task 2: techniques.py — 11개 기법 메타데이터 정의

**Files:**
- Create: `promptgen/techniques.py`
- Test: `tests/promptgen/test_techniques.py`

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/promptgen/test_techniques.py`:
```python
from promptgen.techniques import TECHNIQUES, get_technique_names, get_technique


def test_techniques_count():
    assert len(TECHNIQUES) == 11


def test_all_techniques_have_required_fields():
    for t in TECHNIQUES:
        assert "id" in t
        assert "name" in t
        assert "description" in t
        assert "instruction" in t


def test_get_technique_names_returns_all_names():
    names = get_technique_names()
    assert len(names) == 11
    assert "Few-shot" in names


def test_get_technique_by_id():
    t = get_technique("few_shot")
    assert t["name"] == "Few-shot"
    assert len(t["instruction"]) > 0


def test_get_technique_invalid_id_raises():
    import pytest
    with pytest.raises(KeyError):
        get_technique("nonexistent")
```

- [ ] **Step 2: 테스트 실패 확인**

```bash
python -m pytest tests/promptgen/test_techniques.py -v
```

Expected: FAIL (ImportError — 모듈 없음)

- [ ] **Step 3: techniques.py 구현**

`promptgen/techniques.py`:
```python
"""11개 프롬프팅 기법 메타데이터 및 Ollama 지시 프롬프트."""

TECHNIQUES: list[dict] = [
    {
        "id": "multilayer_context",
        "name": "다중 계층 컨텍스트",
        "description": "역할·배경·제약을 계층적으로 명시해 모델이 컨텍스트를 구조적으로 이해하게 한다.",
        "instruction": (
            "아래 프롬프트를 다중 계층 컨텍스트 기법으로 재작성하라. "
            "역할(Role), 배경(Background), 제약(Constraints) 세 계층을 명확히 구분하여 작성하라."
        ),
    },
    {
        "id": "xml_tags",
        "name": "XML 태그",
        "description": "입력과 지시를 XML 태그로 감싸 모델이 구조를 명확히 인식하게 한다.",
        "instruction": (
            "아래 프롬프트를 XML 태그 기법으로 재작성하라. "
            "<task>, <input>, <instructions>, <output_format> 등 적절한 태그로 내용을 구조화하라."
        ),
    },
    {
        "id": "positional_bias",
        "name": "위치 편향 정렬",
        "description": "가장 중요한 지시를 프롬프트 앞과 뒤에 배치해 모델의 위치 편향을 활용한다.",
        "instruction": (
            "아래 프롬프트를 위치 편향 정렬 기법으로 재작성하라. "
            "핵심 지시를 프롬프트의 처음과 끝에 반복 배치하라."
        ),
    },
    {
        "id": "prefilling",
        "name": "Prefilling",
        "description": "모델 응답의 시작 부분을 미리 채워 원하는 형식으로 출력을 유도한다.",
        "instruction": (
            "아래 프롬프트를 Prefilling 기법으로 재작성하라. "
            "프롬프트 끝에 모델이 이어받을 응답 시작 텍스트(예: '결과:\\n1.')를 추가하라."
        ),
    },
    {
        "id": "extended_thinking",
        "name": "Extended Thinking",
        "description": "모델이 응답 전 내부적으로 깊이 추론하도록 명시적으로 요청한다.",
        "instruction": (
            "아래 프롬프트를 Extended Thinking 기법으로 재작성하라. "
            "모델이 답변 전에 단계적으로 깊이 생각하도록 명시적으로 지시하라."
        ),
    },
    {
        "id": "plan_mode",
        "name": "Plan Mode",
        "description": "실행 전 계획을 먼저 수립하도록 요청해 구조적 사고를 유도한다.",
        "instruction": (
            "아래 프롬프트를 Plan Mode 기법으로 재작성하라. "
            "먼저 실행 계획을 작성하고, 계획 승인 후 실행하는 두 단계로 구성하라."
        ),
    },
    {
        "id": "self_verification",
        "name": "자가 검증 루프",
        "description": "모델이 스스로 결과를 검토하고 오류를 수정하도록 검증 단계를 포함시킨다.",
        "instruction": (
            "아래 프롬프트를 자가 검증 루프 기법으로 재작성하라. "
            "답변 생성 후 스스로 검토하고 오류가 있으면 수정하는 단계를 명시하라."
        ),
    },
    {
        "id": "few_shot",
        "name": "Few-shot",
        "description": "2~3개의 입출력 예시를 제공해 원하는 형식과 패턴을 학습시킨다.",
        "instruction": (
            "아래 프롬프트를 Few-shot 기법으로 재작성하라. "
            "원하는 입출력 형식의 예시를 2~3개 포함하고, 이어서 실제 입력을 제시하라."
        ),
    },
    {
        "id": "role_prompting",
        "name": "Role Prompting",
        "description": "모델에게 특정 전문가 역할을 부여해 해당 관점에서 답변하게 한다.",
        "instruction": (
            "아래 프롬프트를 Role Prompting 기법으로 재작성하라. "
            "모델에게 적절한 전문가 역할을 부여하는 문장을 프롬프트 앞에 추가하라."
        ),
    },
    {
        "id": "plain_cot",
        "name": "Plain CoT",
        "description": "단계별 사고 과정을 명시적으로 서술하도록 요청해 논리적 추론을 유도한다.",
        "instruction": (
            "아래 프롬프트를 Plain CoT(Chain of Thought) 기법으로 재작성하라. "
            "'단계별로 생각해보자' 또는 'Let\\'s think step by step' 등의 지시를 추가하라."
        ),
    },
    {
        "id": "markdown_headers",
        "name": "마크다운 헤더",
        "description": "마크다운 헤더로 프롬프트 섹션을 구분해 가독성과 구조적 명확성을 높인다.",
        "instruction": (
            "아래 프롬프트를 마크다운 헤더 기법으로 재작성하라. "
            "## 역할, ## 작업, ## 입력, ## 출력 형식 등의 헤더로 내용을 구조화하라."
        ),
    },
]


def get_technique_names() -> list[str]:
    """모든 기법의 표시 이름 목록을 반환한다."""
    return [t["name"] for t in TECHNIQUES]


def get_technique(technique_id: str) -> dict:
    """ID로 기법을 조회한다. 없으면 KeyError를 발생시킨다."""
    for t in TECHNIQUES:
        if t["id"] == technique_id:
            return t
    raise KeyError(f"기법 ID '{technique_id}'를 찾을 수 없습니다.")
```

- [ ] **Step 4: 테스트 통과 확인**

```bash
python -m pytest tests/promptgen/test_techniques.py -v
```

Expected: 4개 테스트 모두 PASS

- [ ] **Step 5: 커밋**

```bash
git add promptgen/techniques.py tests/promptgen/test_techniques.py
git commit -m "feat: add 11 prompting technique definitions"
```

---

## Task 3: workspace.py — 디렉토리 탐색 및 파일 수집

**Files:**
- Create: `promptgen/workspace.py`
- Test: `tests/promptgen/test_workspace.py`

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/promptgen/test_workspace.py`:
```python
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
```

- [ ] **Step 2: 테스트 실패 확인**

```bash
python -m pytest tests/promptgen/test_workspace.py -v
```

Expected: FAIL (ImportError)

- [ ] **Step 3: workspace.py 구현**

`promptgen/workspace.py`:
```python
"""작업 디렉토리 탐색, 파일 내용 수집, CLAUDE.md/SKILL.md 존재 여부 체크."""

import os
from dataclasses import dataclass, field

# 수집 대상 파일명 또는 확장자
_TARGET_FILENAMES = {"README.md", "requirements.txt", "pyproject.toml", "CLAUDE.md"}
_TARGET_EXTENSIONS = {".py", ".md", ".txt", ".toml"}
_SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".venv", "venv"}
_MAX_FILE_SIZE_BYTES = 50_000  # 50KB 초과 파일은 건너뜀
_MAX_FILES = 30  # 최대 수집 파일 수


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

    Args:
        path: 탐색할 절대 경로

    Returns:
        WorkspaceInfo: 수집된 파일 내용 및 경로 정보

    Raises:
        NotADirectoryError: path가 유효한 디렉토리가 아닐 경우
    """
    if not os.path.isdir(path):
        raise NotADirectoryError(f"유효하지 않은 디렉토리 경로입니다: {path}")

    info = WorkspaceInfo(root_path=path)
    file_count = 0

    for dirpath, dirnames, filenames in os.walk(path):
        # 건너뛸 디렉토리 제외 (in-place 수정으로 os.walk 탐색 제어)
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
                # 루트 기준 상대 경로를 키로 사용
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
```

- [ ] **Step 4: 테스트 통과 확인**

```bash
python -m pytest tests/promptgen/test_workspace.py -v
```

Expected: 5개 테스트 모두 PASS

- [ ] **Step 5: 커밋**

```bash
git add promptgen/workspace.py tests/promptgen/test_workspace.py
git commit -m "feat: add workspace scanner for directory context collection"
```

---

## Task 4: ollama_client.py — Ollama API 연동

**Files:**
- Create: `promptgen/ollama_client.py`
- Test: `tests/promptgen/test_ollama_client.py`

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/promptgen/test_ollama_client.py`:
```python
from unittest.mock import MagicMock, patch

from promptgen.ollama_client import list_models, generate, OllamaConnectionError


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
```

- [ ] **Step 2: 테스트 실패 확인**

```bash
python -m pytest tests/promptgen/test_ollama_client.py -v
```

Expected: FAIL (ImportError)

- [ ] **Step 3: ollama_client.py 구현**

`promptgen/ollama_client.py`:
```python
"""Ollama API 연동 — 모델 목록 조회 및 텍스트 생성."""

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
```

- [ ] **Step 4: 테스트 통과 확인**

```bash
python -m pytest tests/promptgen/test_ollama_client.py -v
```

Expected: 4개 테스트 모두 PASS

- [ ] **Step 5: 커밋**

```bash
git add promptgen/ollama_client.py tests/promptgen/test_ollama_client.py
git commit -m "feat: add ollama client for model listing and text generation"
```

---

## Task 5: generators/prompt_gen.py — 기법 적용 프롬프트 생성

**Files:**
- Create: `promptgen/generators/prompt_gen.py`
- Test: `tests/promptgen/test_prompt_gen.py`

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/promptgen/test_prompt_gen.py`:
```python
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
```

- [ ] **Step 2: 테스트 실패 확인**

```bash
python -m pytest tests/promptgen/test_prompt_gen.py -v
```

Expected: FAIL (ImportError)

- [ ] **Step 3: prompt_gen.py 구현**

`promptgen/generators/prompt_gen.py`:
```python
"""선택된 프롬프팅 기법 조합 → Ollama 호출 → 최적화 프롬프트 반환."""

from promptgen.ollama_client import generate
from promptgen.techniques import get_technique


def build_system_prompt(technique_ids: list[str], workspace_context: str) -> str:
    """선택된 기법 ID 목록으로 Ollama 시스템 프롬프트를 구성한다.

    Args:
        technique_ids: 적용할 기법 ID 목록 (1개 이상)
        workspace_context: workspace.py가 수집한 프로젝트 파일 컨텍스트

    Returns:
        Ollama에 전달할 시스템 프롬프트 문자열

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
    """기법을 적용한 최적화 프롬프트를 생성한다.

    Args:
        model: Ollama 모델명
        technique_ids: 적용할 기법 ID 목록
        original_prompt: 사용자의 원본 프롬프트
        workspace_context: 프로젝트 파일 컨텍스트 문자열

    Returns:
        최적화된 프롬프트 텍스트
    """
    system_prompt = build_system_prompt(technique_ids, workspace_context)
    return generate(model=model, system_prompt=system_prompt, user_prompt=original_prompt)
```

- [ ] **Step 4: 테스트 통과 확인**

```bash
python -m pytest tests/promptgen/test_prompt_gen.py -v
```

Expected: 5개 테스트 모두 PASS

- [ ] **Step 5: 커밋**

```bash
git add promptgen/generators/prompt_gen.py tests/promptgen/test_prompt_gen.py
git commit -m "feat: add prompt generator with technique composition"
```

---

## Task 6: generators/claude_md.py 및 skill_md.py — 파일 생성기

**Files:**
- Create: `promptgen/generators/claude_md.py`
- Create: `promptgen/generators/skill_md.py`
- Test: `tests/promptgen/test_claude_md.py`
- Test: `tests/promptgen/test_skill_md.py`

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/promptgen/test_claude_md.py`:
```python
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
```

`tests/promptgen/test_skill_md.py`:
```python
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
```

- [ ] **Step 2: 테스트 실패 확인**

```bash
python -m pytest tests/promptgen/test_claude_md.py tests/promptgen/test_skill_md.py -v
```

Expected: FAIL (ImportError)

- [ ] **Step 3: claude_md.py 구현**

`promptgen/generators/claude_md.py`:
```python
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
    """프로젝트 설명과 컨텍스트를 바탕으로 CLAUDE.md 내용을 생성한다.

    Args:
        model: Ollama 모델명
        project_description: 사용자가 입력한 프로젝트 설명
        workspace_context: workspace.py가 수집한 파일 컨텍스트

    Returns:
        생성된 CLAUDE.md 파일 내용 문자열
    """
    user_prompt = f"프로젝트 설명: {project_description}"
    if workspace_context.strip():
        user_prompt += f"\n\n프로젝트 파일 컨텍스트:\n{workspace_context}"
    return generate(model=model, system_prompt=_SYSTEM_PROMPT, user_prompt=user_prompt)
```

- [ ] **Step 4: skill_md.py 구현**

`promptgen/generators/skill_md.py`:
```python
"""SKILL.md 파일 내용 생성."""

from promptgen.ollama_client import generate

_SYSTEM_PROMPT = """당신은 Claude Code 스킬 작성 전문가입니다.
사용자가 설명한 작업에 맞는 Claude Code 스킬(skill) 파일을 작성하세요.

스킬 파일은 다음 형식을 따릅니다:
```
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
```

스킬 파일 내용만 출력하세요."""


def generate_skill_md(
    model: str,
    skill_description: str,
    workspace_context: str,
) -> str:
    """스킬 설명을 바탕으로 SKILL.md 내용을 생성한다.

    Args:
        model: Ollama 모델명
        skill_description: 사용자가 입력한 스킬 설명
        workspace_context: workspace.py가 수집한 파일 컨텍스트

    Returns:
        생성된 SKILL.md 파일 내용 문자열
    """
    user_prompt = f"스킬 설명: {skill_description}"
    if workspace_context.strip():
        user_prompt += f"\n\n프로젝트 파일 컨텍스트:\n{workspace_context}"
    return generate(model=model, system_prompt=_SYSTEM_PROMPT, user_prompt=user_prompt)
```

- [ ] **Step 5: 테스트 통과 확인**

```bash
python -m pytest tests/promptgen/test_claude_md.py tests/promptgen/test_skill_md.py -v
```

Expected: 4개 테스트 모두 PASS

- [ ] **Step 6: 커밋**

```bash
git add promptgen/generators/claude_md.py promptgen/generators/skill_md.py \
        tests/promptgen/test_claude_md.py tests/promptgen/test_skill_md.py
git commit -m "feat: add CLAUDE.md and SKILL.md generators"
```

---

## Task 7: app.py — Streamlit UI 구현

**Files:**
- Create: `promptgen/app.py`

> UI는 자동화 테스트 없이 수동으로 검증한다. Ollama 서버가 실행 중이어야 한다.

- [ ] **Step 1: app.py 구현**

`promptgen/app.py`:
```python
"""Streamlit 메인 앱 — 자동 프롬프트 생성 툴."""

import os
import streamlit as st

from promptgen.techniques import TECHNIQUES
from promptgen.workspace import scan_workspace, check_claude_files, WorkspaceInfo
from promptgen.ollama_client import list_models, OllamaConnectionError
from promptgen.generators.prompt_gen import generate_optimized_prompt
from promptgen.generators.claude_md import generate_claude_md
from promptgen.generators.skill_md import generate_skill_md

st.set_page_config(page_title="Claude Code 프롬프트 생성기", layout="wide")

# ── 사이드바: 작업 디렉토리 설정 ──────────────────────────────────────────
with st.sidebar:
    st.header("설정")
    default_path = os.getcwd()
    workspace_path = st.text_input(
        "작업 디렉토리 경로",
        value=default_path,
        help="CLAUDE.md / SKILL.md 존재 여부 체크 및 프로젝트 컨텍스트 수집에 사용됩니다.",
    )

    workspace_info: WorkspaceInfo | None = None
    claude_file_status: dict = {"claude_md": False, "skill_md": False}

    if workspace_path:
        try:
            workspace_info = scan_workspace(workspace_path)
            claude_file_status = check_claude_files(workspace_path)
            st.success(f"디렉토리 로드 완료 ({len(workspace_info.collected_files)}개 파일 수집)")
        except NotADirectoryError:
            st.error("유효하지 않은 경로입니다. 절대 경로를 입력해주세요.")

    st.divider()

    # Ollama 모델 선택
    st.subheader("Ollama 모델")
    try:
        available_models = list_models()
        if available_models:
            selected_model = st.selectbox("모델 선택", available_models)
        else:
            st.warning("사용 가능한 모델이 없습니다.")
            selected_model = st.text_input("모델명 직접 입력", value="llama3.2")
    except OllamaConnectionError:
        st.error("Ollama 서버에 연결할 수 없습니다. `ollama serve`를 실행해주세요.")
        selected_model = st.text_input("모델명 직접 입력", value="llama3.2")

workspace_context = workspace_info.build_context_string() if workspace_info else ""

# ── 탭 구성 ───────────────────────────────────────────────────────────────
tab1, tab2 = st.tabs(["프롬프트 생성", "CLAUDE.md / SKILL.md"])

# ── 탭 1: 프롬프트 생성 ───────────────────────────────────────────────────
with tab1:
    st.header("프롬프트 생성")

    # 기법 선택 버튼
    st.subheader("Step 1: 프롬프팅 기법 선택")
    st.caption("적용할 기법을 클릭하여 선택/해제하세요. (복수 선택 가능)")

    if "selected_techniques" not in st.session_state:
        st.session_state.selected_techniques = set()

    cols = st.columns(4)
    for i, technique in enumerate(TECHNIQUES):
        col = cols[i % 4]
        is_selected = technique["id"] in st.session_state.selected_techniques
        label = f"{'✅ ' if is_selected else ''}{technique['name']}"
        if col.button(label, key=f"tech_{technique['id']}", use_container_width=True,
                      help=technique["description"]):
            if technique["id"] in st.session_state.selected_techniques:
                st.session_state.selected_techniques.discard(technique["id"])
            else:
                st.session_state.selected_techniques.add(technique["id"])
            st.rerun()

    if st.session_state.selected_techniques:
        selected_names = [
            t["name"] for t in TECHNIQUES
            if t["id"] in st.session_state.selected_techniques
        ]
        st.info(f"선택된 기법: {', '.join(selected_names)}")

    st.divider()

    # 원본 프롬프트 입력
    st.subheader("Step 2: 원본 프롬프트 입력")
    original_prompt = st.text_area(
        "ClaudeCode에 입력할 원본 프롬프트를 입력하세요.",
        height=150,
        placeholder="예: 이 Python 코드를 리팩터링해줘. 가독성을 높이고 중복을 제거해줘.",
    )

    st.divider()

    # 생성 버튼
    if st.button("생성하기", type="primary", use_container_width=True):
        if not st.session_state.selected_techniques:
            st.warning("기법을 1개 이상 선택해주세요.")
        elif not original_prompt.strip():
            st.warning("원본 프롬프트를 입력해주세요.")
        else:
            with st.spinner("Ollama가 프롬프트를 최적화하는 중..."):
                try:
                    result = generate_optimized_prompt(
                        model=selected_model,
                        technique_ids=list(st.session_state.selected_techniques),
                        original_prompt=original_prompt,
                        workspace_context=workspace_context,
                    )
                    st.session_state.prompt_result = result
                except OllamaConnectionError as e:
                    st.error(f"생성 실패: {e}")

    # 결과 표시
    if "prompt_result" in st.session_state:
        st.subheader("결과: 최적화된 프롬프트")
        st.text_area("결과", value=st.session_state.prompt_result, height=300, key="result_display")
        col1, col2 = st.columns(2)
        col1.download_button(
            "⬇ 다운로드 (.txt)",
            data=st.session_state.prompt_result,
            file_name="optimized_prompt.txt",
            mime="text/plain",
        )

# ── 탭 2: CLAUDE.md / SKILL.md ────────────────────────────────────────────
with tab2:
    st.header("CLAUDE.md / SKILL.md 관리")

    # 환경 체크 결과 표시
    st.subheader("환경 체크")
    col1, col2 = st.columns(2)
    with col1:
        if claude_file_status["claude_md"]:
            st.success("CLAUDE.md 존재함")
        else:
            st.warning("CLAUDE.md 없음 — 생성을 추천합니다.")
    with col2:
        if claude_file_status["skill_md"]:
            st.success(".claude/skills/ 내 스킬 파일 존재함")
        else:
            st.warning("스킬 파일 없음 — 생성을 추천합니다.")

    st.divider()

    # CLAUDE.md 생성
    st.subheader("CLAUDE.md 생성")
    project_description = st.text_area(
        "프로젝트를 설명해주세요.",
        height=100,
        placeholder="예: Python으로 만든 웹 스크래퍼입니다. FastAPI 백엔드와 SQLite를 사용합니다.",
        key="claude_md_desc",
    )
    if st.button("CLAUDE.md 생성하기", use_container_width=True):
        if not project_description.strip():
            st.warning("프로젝트 설명을 입력해주세요.")
        else:
            with st.spinner("CLAUDE.md를 생성하는 중..."):
                try:
                    result = generate_claude_md(
                        model=selected_model,
                        project_description=project_description,
                        workspace_context=workspace_context,
                    )
                    st.session_state.claude_md_result = result
                except OllamaConnectionError as e:
                    st.error(f"생성 실패: {e}")

    if "claude_md_result" in st.session_state:
        st.text_area("CLAUDE.md 내용", value=st.session_state.claude_md_result, height=300)
        st.download_button(
            "⬇ CLAUDE.md 다운로드",
            data=st.session_state.claude_md_result,
            file_name="CLAUDE.md",
            mime="text/markdown",
        )

    st.divider()

    # SKILL.md 생성
    st.subheader("SKILL.md 생성")
    skill_description = st.text_area(
        "만들 스킬을 설명해주세요.",
        height=100,
        placeholder="예: PR을 생성하기 전에 코드를 검토하고 테스트를 실행하는 스킬",
        key="skill_md_desc",
    )
    if st.button("SKILL.md 생성하기", use_container_width=True):
        if not skill_description.strip():
            st.warning("스킬 설명을 입력해주세요.")
        else:
            with st.spinner("SKILL.md를 생성하는 중..."):
                try:
                    result = generate_skill_md(
                        model=selected_model,
                        skill_description=skill_description,
                        workspace_context=workspace_context,
                    )
                    st.session_state.skill_md_result = result
                except OllamaConnectionError as e:
                    st.error(f"생성 실패: {e}")

    if "skill_md_result" in st.session_state:
        st.text_area("SKILL.md 내용", value=st.session_state.skill_md_result, height=300)
        st.download_button(
            "⬇ SKILL.md 다운로드",
            data=st.session_state.skill_md_result,
            file_name="skill.md",
            mime="text/markdown",
        )
```

- [ ] **Step 2: 앱 실행 확인**

```bash
streamlit run promptgen/app.py
```

Expected: 브라우저에서 앱 로드, 사이드바에 경로 입력 필드, 탭 2개 표시

- [ ] **Step 3: 수동 검증 체크리스트**
  - [ ] 사이드바 경로 입력 → 파일 수집 완료 메시지 표시
  - [ ] 잘못된 경로 입력 → 에러 메시지 표시
  - [ ] 탭 1에서 기법 버튼 클릭 → 토글(✅ 표시) 동작
  - [ ] 원본 프롬프트 없이 생성 클릭 → 경고 메시지
  - [ ] 기법 미선택 후 생성 클릭 → 경고 메시지
  - [ ] 탭 2에서 환경 체크 결과 표시 확인
  - [ ] CLAUDE.md 생성 → 결과 표시 + 다운로드 버튼 동작

- [ ] **Step 4: 커밋**

```bash
git add promptgen/app.py
git commit -m "feat: add streamlit UI for prompt generation and file management"
```

---

## Task 8: 전체 테스트 실행 및 최종 확인

**Files:** 없음 (검증 전용)

- [ ] **Step 1: 전체 테스트 실행**

```bash
python -m pytest tests/promptgen/ -v
```

Expected: 전체 PASS (UI 테스트 제외)

- [ ] **Step 2: 기존 테스트 회귀 확인**

```bash
python -m pytest tests/ -v
```

Expected: 기존 테스트 모두 PASS, 신규 테스트 모두 PASS

- [ ] **Step 3: 최종 커밋**

```bash
git add .
git commit -m "chore: verify all tests pass for promptgen feature"
```
