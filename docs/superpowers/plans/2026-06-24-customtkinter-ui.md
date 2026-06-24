# CustomTkinter UI 재구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Streamlit 웹 앱을 CustomTkinter 네이티브 윈도우 앱으로 재구현하고, Ollama 스트리밍으로 응답을 실시간 표시하여 체감 속도를 개선한다.

**Architecture:** `promptgen/app.py`를 CustomTkinter 기반으로 교체한다. `ollama_client.py`에 스트리밍 생성 함수를 추가하고, UI는 탭 구조(프롬프트 생성 / CLAUDE.md·SKILL.md)를 유지한다. 기법 선택은 토글 버튼, 결과는 실시간 텍스트박스에 스트리밍으로 출력한다.

**Tech Stack:** Python 3.11+, customtkinter 5.x, ollama 0.2+ (streaming), tkinter (표준 라이브러리)

---

## 파일 구조

| 파일 | 역할 | 신규/수정 |
|------|------|-----------|
| `promptgen/app.py` | CustomTkinter 메인 앱 (Streamlit 완전 교체) | 수정 |
| `promptgen/ollama_client.py` | `generate_stream()` 스트리밍 함수 추가 | 수정 |
| `requirements.txt` | customtkinter 추가 | 수정 |
| `run.bat` | 실행 명령어 수정 (streamlit → python) | 수정 |
| `tests/promptgen/test_ollama_client.py` | 스트리밍 함수 테스트 추가 | 수정 |

---

## Task 1: 의존성 추가 및 스트리밍 함수 구현

**Files:**
- Modify: `requirements.txt`
- Modify: `promptgen/ollama_client.py`
- Modify: `tests/promptgen/test_ollama_client.py`

- [ ] **Step 1: requirements.txt에 customtkinter 추가**

```
anthropic>=0.40.0
python-dotenv>=1.0.0
tabulate>=0.9.0
pytest>=8.0.0
streamlit>=1.35.0
ollama>=0.2.0
customtkinter>=5.2.0
```

- [ ] **Step 2: customtkinter 설치 확인**

```bash
pip install customtkinter
```

Expected: 설치 완료, 에러 없음

- [ ] **Step 3: 스트리밍 테스트 작성**

`tests/promptgen/test_ollama_client.py` 기존 파일 끝에 추가:

```python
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
```

- [ ] **Step 4: 테스트 실패 확인**

```bash
python -m pytest tests/promptgen/test_ollama_client.py -v
```

Expected: FAIL (ImportError: cannot import name 'generate_stream')

- [ ] **Step 5: generate_stream() 구현**

`promptgen/ollama_client.py`에 아래 함수 추가 (파일 끝에):

```python
from typing import Generator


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
```

- [ ] **Step 6: 테스트 통과 확인**

```bash
python -m pytest tests/promptgen/test_ollama_client.py -v
```

Expected: 6개 테스트 모두 PASS

- [ ] **Step 7: 커밋**

```bash
git add requirements.txt promptgen/ollama_client.py tests/promptgen/test_ollama_client.py
git commit -m "feat: add streaming support to ollama_client and customtkinter dep"
```

---

## Task 2: CustomTkinter 메인 앱 구현

**Files:**
- Modify: `promptgen/app.py` (Streamlit 코드 완전 교체)

- [ ] **Step 1: app.py 전체 교체**

`promptgen/app.py` 내용을 아래로 완전히 교체:

```python
"""CustomTkinter 메인 앱 — 자동 프롬프트 생성 툴."""

import os
import threading
import tkinter as tk
from tkinter import filedialog

import customtkinter as ctk

from promptgen.techniques import TECHNIQUES
from promptgen.workspace import scan_workspace, check_claude_files
from promptgen.ollama_client import list_models, generate_stream, OllamaConnectionError
from promptgen.generators.prompt_gen import build_system_prompt
from promptgen.generators.claude_md import generate_claude_md
from promptgen.generators.skill_md import generate_skill_md

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Claude Code 프롬프트 생성기")
        self.geometry("1100x750")
        self.minsize(900, 600)

        self._selected_techniques: set[str] = set()
        self._workspace_context: str = ""
        self._model_var = ctk.StringVar(value="llama3.2:1b")

        self._build_sidebar()
        self._build_main()

    # ── 사이드바 ──────────────────────────────────────────────────────────
    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=240, corner_radius=0)
        sidebar.pack(side="left", fill="y", padx=0, pady=0)
        sidebar.pack_propagate(False)

        ctk.CTkLabel(sidebar, text="설정", font=ctk.CTkFont(size=16, weight="bold")).pack(
            pady=(20, 10), padx=15, anchor="w"
        )

        # 작업 디렉토리
        ctk.CTkLabel(sidebar, text="작업 디렉토리").pack(padx=15, anchor="w")
        path_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        path_frame.pack(fill="x", padx=15, pady=(2, 8))

        self._path_entry = ctk.CTkEntry(path_frame, placeholder_text="경로 입력...")
        self._path_entry.pack(side="left", fill="x", expand=True)
        self._path_entry.insert(0, os.getcwd())

        ctk.CTkButton(path_frame, text="찾기", width=40, command=self._browse_dir).pack(
            side="right", padx=(4, 0)
        )
        ctk.CTkButton(sidebar, text="디렉토리 로드", command=self._load_workspace).pack(
            fill="x", padx=15, pady=(0, 4)
        )

        self._workspace_status = ctk.CTkLabel(
            sidebar, text="", text_color="gray", wraplength=200, font=ctk.CTkFont(size=11)
        )
        self._workspace_status.pack(padx=15, anchor="w")

        ctk.CTkFrame(sidebar, height=1, fg_color="gray30").pack(fill="x", padx=15, pady=12)

        # Ollama 모델 선택
        ctk.CTkLabel(sidebar, text="Ollama 모델").pack(padx=15, anchor="w")
        self._model_menu = ctk.CTkOptionMenu(sidebar, variable=self._model_var, values=["llama3.2:1b"])
        self._model_menu.pack(fill="x", padx=15, pady=(2, 4))
        ctk.CTkButton(sidebar, text="모델 목록 새로고침", command=self._refresh_models).pack(
            fill="x", padx=15, pady=(0, 8)
        )
        self._model_status = ctk.CTkLabel(
            sidebar, text="", text_color="gray", font=ctk.CTkFont(size=11)
        )
        self._model_status.pack(padx=15, anchor="w")

        # 앱 시작 시 자동 로드
        self.after(100, self._load_workspace)
        self.after(200, self._refresh_models)

    def _browse_dir(self):
        path = filedialog.askdirectory()
        if path:
            self._path_entry.delete(0, "end")
            self._path_entry.insert(0, path)

    def _load_workspace(self):
        path = self._path_entry.get().strip()
        if not path:
            return
        try:
            info = scan_workspace(path)
            status = check_claude_files(path)
            self._workspace_context = info.build_context_string()

            parts = [f"✅ {len(info.collected_files)}개 파일 수집"]
            if not status["claude_md"]:
                parts.append("⚠ CLAUDE.md 없음")
            if not status["skill_md"]:
                parts.append("⚠ SKILL 없음")
            self._workspace_status.configure(
                text="\n".join(parts), text_color="lightgreen" if status["claude_md"] else "orange"
            )
            # 탭 2 환경 체크 갱신
            self._update_env_check(status)
        except NotADirectoryError:
            self._workspace_status.configure(text="❌ 유효하지 않은 경로", text_color="red")

    def _refresh_models(self):
        try:
            models = list_models()
            if models:
                self._model_menu.configure(values=models)
                if self._model_var.get() not in models:
                    self._model_var.set(models[0])
                self._model_status.configure(text=f"{len(models)}개 모델", text_color="lightgreen")
            else:
                self._model_status.configure(text="모델 없음", text_color="orange")
        except OllamaConnectionError:
            self._model_status.configure(text="❌ Ollama 연결 실패", text_color="red")

    # ── 메인 탭 ───────────────────────────────────────────────────────────
    def _build_main(self):
        self._tabview = ctk.CTkTabview(self)
        self._tabview.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        self._tabview.add("프롬프트 생성")
        self._tabview.add("CLAUDE.md / SKILL.md")

        self._build_tab1(self._tabview.tab("프롬프트 생성"))
        self._build_tab2(self._tabview.tab("CLAUDE.md / SKILL.md"))

    # ── 탭 1: 프롬프트 생성 ───────────────────────────────────────────────
    def _build_tab1(self, tab):
        # 기법 선택 영역
        ctk.CTkLabel(tab, text="Step 1: 프롬프팅 기법 선택", font=ctk.CTkFont(size=13, weight="bold")).pack(
            anchor="w", padx=5, pady=(8, 4)
        )
        ctk.CTkLabel(tab, text="클릭하여 선택/해제 (복수 선택 가능)", text_color="gray").pack(
            anchor="w", padx=5
        )

        btn_frame = ctk.CTkFrame(tab, fg_color="transparent")
        btn_frame.pack(fill="x", padx=5, pady=6)

        self._tech_buttons: dict[str, ctk.CTkButton] = {}
        cols = 4
        for i, t in enumerate(TECHNIQUES):
            btn = ctk.CTkButton(
                btn_frame,
                text=t["name"],
                width=120,
                fg_color="gray30",
                hover_color="gray40",
                command=lambda tid=t["id"]: self._toggle_technique(tid),
            )
            btn.grid(row=i // cols, column=i % cols, padx=4, pady=3, sticky="ew")
            self._tech_buttons[t["id"]] = btn

        for c in range(cols):
            btn_frame.columnconfigure(c, weight=1)

        self._selected_label = ctk.CTkLabel(tab, text="선택된 기법: 없음", text_color="gray")
        self._selected_label.pack(anchor="w", padx=5, pady=(2, 6))

        ctk.CTkFrame(tab, height=1, fg_color="gray30").pack(fill="x", padx=5, pady=4)

        # 원본 프롬프트 입력
        ctk.CTkLabel(tab, text="Step 2: 원본 프롬프트 입력", font=ctk.CTkFont(size=13, weight="bold")).pack(
            anchor="w", padx=5, pady=(6, 2)
        )
        self._prompt_input = ctk.CTkTextbox(tab, height=90)
        self._prompt_input.pack(fill="x", padx=5, pady=(0, 6))
        self._prompt_input.insert("1.0", "예: 이 Python 코드를 리팩터링해줘. 가독성을 높이고 중복을 제거해줘.")

        # 생성 버튼
        self._gen_btn = ctk.CTkButton(
            tab, text="생성하기", height=36, font=ctk.CTkFont(size=13, weight="bold"),
            command=self._generate_prompt
        )
        self._gen_btn.pack(fill="x", padx=5, pady=4)

        self._tab1_status = ctk.CTkLabel(tab, text="", text_color="orange")
        self._tab1_status.pack(anchor="w", padx=5)

        # 결과
        ctk.CTkLabel(tab, text="결과: 최적화된 프롬프트", font=ctk.CTkFont(size=13, weight="bold")).pack(
            anchor="w", padx=5, pady=(6, 2)
        )
        self._result_box = ctk.CTkTextbox(tab, height=160, state="disabled")
        self._result_box.pack(fill="both", expand=True, padx=5, pady=(0, 4))

        ctk.CTkButton(tab, text="⬇ 결과 복사", command=self._copy_result).pack(
            side="left", padx=5, pady=4
        )
        ctk.CTkButton(tab, text="💾 파일로 저장", command=self._save_result).pack(
            side="left", padx=5, pady=4
        )

    def _toggle_technique(self, tid: str):
        btn = self._tech_buttons[tid]
        if tid in self._selected_techniques:
            self._selected_techniques.discard(tid)
            btn.configure(fg_color="gray30", hover_color="gray40")
        else:
            self._selected_techniques.add(tid)
            btn.configure(fg_color="#1f538d", hover_color="#1a4570")

        names = [t["name"] for t in TECHNIQUES if t["id"] in self._selected_techniques]
        self._selected_label.configure(
            text=f"선택된 기법: {', '.join(names)}" if names else "선택된 기법: 없음",
            text_color="lightblue" if names else "gray",
        )

    def _generate_prompt(self):
        if not self._selected_techniques:
            self._tab1_status.configure(text="⚠ 기법을 1개 이상 선택해주세요.", text_color="orange")
            return
        original = self._prompt_input.get("1.0", "end").strip()
        if not original:
            self._tab1_status.configure(text="⚠ 원본 프롬프트를 입력해주세요.", text_color="orange")
            return

        self._tab1_status.configure(text="생성 중...", text_color="lightblue")
        self._gen_btn.configure(state="disabled")
        self._result_box.configure(state="normal")
        self._result_box.delete("1.0", "end")
        self._result_box.configure(state="disabled")

        def run():
            try:
                system_prompt = build_system_prompt(
                    list(self._selected_techniques), self._workspace_context
                )
                full_text = ""
                for chunk in generate_stream(
                    model=self._model_var.get(),
                    system_prompt=system_prompt,
                    user_prompt=original,
                ):
                    full_text += chunk
                    self._stream_to_box(self._result_box, chunk)
                self.after(0, lambda: self._tab1_status.configure(
                    text="✅ 생성 완료", text_color="lightgreen"
                ))
            except OllamaConnectionError as e:
                self.after(0, lambda: self._tab1_status.configure(
                    text=f"❌ {e}", text_color="red"
                ))
            finally:
                self.after(0, lambda: self._gen_btn.configure(state="normal"))

        threading.Thread(target=run, daemon=True).start()

    def _stream_to_box(self, box: ctk.CTkTextbox, chunk: str):
        def _insert():
            box.configure(state="normal")
            box.insert("end", chunk)
            box.see("end")
            box.configure(state="disabled")
        self.after(0, _insert)

    def _copy_result(self):
        text = self._result_box.get("1.0", "end").strip()
        if text:
            self.clipboard_clear()
            self.clipboard_append(text)

    def _save_result(self):
        text = self._result_box.get("1.0", "end").strip()
        if not text:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile="optimized_prompt.txt",
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)

    # ── 탭 2: CLAUDE.md / SKILL.md ────────────────────────────────────────
    def _build_tab2(self, tab):
        # 환경 체크
        ctk.CTkLabel(tab, text="환경 체크", font=ctk.CTkFont(size=13, weight="bold")).pack(
            anchor="w", padx=5, pady=(8, 4)
        )
        self._env_claude = ctk.CTkLabel(tab, text="CLAUDE.md: 확인 전", text_color="gray")
        self._env_claude.pack(anchor="w", padx=5)
        self._env_skill = ctk.CTkLabel(tab, text="SKILL: 확인 전", text_color="gray")
        self._env_skill.pack(anchor="w", padx=5, pady=(0, 8))

        ctk.CTkFrame(tab, height=1, fg_color="gray30").pack(fill="x", padx=5, pady=4)

        # CLAUDE.md 생성
        ctk.CTkLabel(tab, text="CLAUDE.md 생성", font=ctk.CTkFont(size=13, weight="bold")).pack(
            anchor="w", padx=5, pady=(6, 2)
        )
        self._claude_desc = ctk.CTkTextbox(tab, height=70)
        self._claude_desc.pack(fill="x", padx=5, pady=(0, 4))
        self._claude_desc.insert("1.0", "프로젝트를 설명해주세요...")

        self._claude_gen_btn = ctk.CTkButton(tab, text="CLAUDE.md 생성하기", command=self._generate_claude_md)
        self._claude_gen_btn.pack(fill="x", padx=5, pady=(0, 4))

        self._claude_status = ctk.CTkLabel(tab, text="", text_color="gray")
        self._claude_status.pack(anchor="w", padx=5)

        self._claude_result = ctk.CTkTextbox(tab, height=120, state="disabled")
        self._claude_result.pack(fill="x", padx=5, pady=(2, 2))

        ctk.CTkButton(tab, text="💾 CLAUDE.md 저장", command=lambda: self._save_box(
            self._claude_result, "CLAUDE.md", [("Markdown", "*.md")]
        )).pack(side="left", padx=5, pady=2)

        ctk.CTkFrame(tab, height=1, fg_color="gray30").pack(fill="x", padx=5, pady=8)

        # SKILL.md 생성
        ctk.CTkLabel(tab, text="SKILL.md 생성", font=ctk.CTkFont(size=13, weight="bold")).pack(
            anchor="w", padx=5, pady=(0, 2)
        )
        self._skill_desc = ctk.CTkTextbox(tab, height=70)
        self._skill_desc.pack(fill="x", padx=5, pady=(0, 4))
        self._skill_desc.insert("1.0", "만들 스킬을 설명해주세요...")

        self._skill_gen_btn = ctk.CTkButton(tab, text="SKILL.md 생성하기", command=self._generate_skill_md)
        self._skill_gen_btn.pack(fill="x", padx=5, pady=(0, 4))

        self._skill_status = ctk.CTkLabel(tab, text="", text_color="gray")
        self._skill_status.pack(anchor="w", padx=5)

        self._skill_result = ctk.CTkTextbox(tab, height=120, state="disabled")
        self._skill_result.pack(fill="both", expand=True, padx=5, pady=(2, 2))

        ctk.CTkButton(tab, text="💾 SKILL.md 저장", command=lambda: self._save_box(
            self._skill_result, "skill.md", [("Markdown", "*.md")]
        )).pack(side="left", padx=5, pady=2)

    def _update_env_check(self, status: dict):
        if status["claude_md"]:
            self._env_claude.configure(text="✅ CLAUDE.md 존재함", text_color="lightgreen")
        else:
            self._env_claude.configure(text="⚠ CLAUDE.md 없음 — 생성 추천", text_color="orange")
        if status["skill_md"]:
            self._env_skill.configure(text="✅ 스킬 파일 존재함", text_color="lightgreen")
        else:
            self._env_skill.configure(text="⚠ 스킬 파일 없음 — 생성 추천", text_color="orange")

    def _generate_claude_md(self):
        desc = self._claude_desc.get("1.0", "end").strip()
        if not desc:
            self._claude_status.configure(text="⚠ 설명을 입력해주세요.", text_color="orange")
            return
        self._claude_status.configure(text="생성 중...", text_color="lightblue")
        self._claude_gen_btn.configure(state="disabled")
        self._claude_result.configure(state="normal")
        self._claude_result.delete("1.0", "end")
        self._claude_result.configure(state="disabled")

        def run():
            try:
                result = generate_claude_md(
                    model=self._model_var.get(),
                    project_description=desc,
                    workspace_context=self._workspace_context,
                )
                def _set():
                    self._claude_result.configure(state="normal")
                    self._claude_result.insert("1.0", result)
                    self._claude_result.configure(state="disabled")
                    self._claude_status.configure(text="✅ 생성 완료", text_color="lightgreen")
                self.after(0, _set)
            except OllamaConnectionError as e:
                self.after(0, lambda: self._claude_status.configure(text=f"❌ {e}", text_color="red"))
            finally:
                self.after(0, lambda: self._claude_gen_btn.configure(state="normal"))

        threading.Thread(target=run, daemon=True).start()

    def _generate_skill_md(self):
        desc = self._skill_desc.get("1.0", "end").strip()
        if not desc:
            self._skill_status.configure(text="⚠ 설명을 입력해주세요.", text_color="orange")
            return
        self._skill_status.configure(text="생성 중...", text_color="lightblue")
        self._skill_gen_btn.configure(state="disabled")
        self._skill_result.configure(state="normal")
        self._skill_result.delete("1.0", "end")
        self._skill_result.configure(state="disabled")

        def run():
            try:
                result = generate_skill_md(
                    model=self._model_var.get(),
                    skill_description=desc,
                    workspace_context=self._workspace_context,
                )
                def _set():
                    self._skill_result.configure(state="normal")
                    self._skill_result.insert("1.0", result)
                    self._skill_result.configure(state="disabled")
                    self._skill_status.configure(text="✅ 생성 완료", text_color="lightgreen")
                self.after(0, _set)
            except OllamaConnectionError as e:
                self.after(0, lambda: self._skill_status.configure(text=f"❌ {e}", text_color="red"))
            finally:
                self.after(0, lambda: self._skill_gen_btn.configure(state="normal"))

        threading.Thread(target=run, daemon=True).start()

    def _save_box(self, box: ctk.CTkTextbox, default_name: str, filetypes: list):
        text = box.get("1.0", "end").strip()
        if not text:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".md",
            filetypes=filetypes,
            initialfile=default_name,
        )
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: syntax 확인**

```bash
python -c "import ast; ast.parse(open('promptgen/app.py').read()); print('Syntax OK')"
```

Expected: `Syntax OK`

- [ ] **Step 3: 앱 실행 확인**

```bash
python -m promptgen.app
```

Expected: CustomTkinter 윈도우 앱 실행, 탭 2개 표시

- [ ] **Step 4: 수동 검증 체크리스트**
  - [ ] 앱 실행 시 윈도우 창 표시 (브라우저 불필요)
  - [ ] 사이드바에서 디렉토리 로드 → 파일 수 표시
  - [ ] 기법 버튼 클릭 → 파란색으로 토글
  - [ ] 생성하기 클릭 → 결과 박스에 실시간 스트리밍 표시
  - [ ] 기법 미선택 시 경고 표시
  - [ ] 탭 2에서 CLAUDE.md 생성 동작

- [ ] **Step 5: 커밋**

```bash
git add promptgen/app.py
git commit -m "feat: replace streamlit with customtkinter native UI with streaming"
```

---

## Task 3: run.bat 업데이트

**Files:**
- Modify: `run.bat`

- [ ] **Step 1: run.bat 수정**

`run.bat` 내용을 아래로 교체:

```bat
@echo off
cd /d C:\Users\sjba1\GIT_Prompting
python -m promptgen.app
pause
```

- [ ] **Step 2: 커밋 및 push**

```bash
git add run.bat
git commit -m "chore: update run.bat for customtkinter app"
git push
```

---

## 자체 검토

**스펙 커버리지:**
- ✅ Streamlit → CustomTkinter 재구현
- ✅ 스트리밍 응답 (generate_stream + threading)
- ✅ 기법 버튼 토글 (파란색 선택/회색 해제)
- ✅ 결과 실시간 스트리밍 표시
- ✅ 파일 저장 (filedialog)
- ✅ CLAUDE.md / SKILL.md 생성
- ✅ 환경 체크 (디렉토리 로드 시 자동)
- ✅ run.bat 업데이트

**타입 일관성:**
- `generate_stream()` → Task 1에서 정의, Task 2 app.py에서 임포트 ✅
- `build_system_prompt()` → 기존 prompt_gen.py에서 임포트 ✅
- `_stream_to_box(box, chunk)` → Task 2 내부에서 정의/사용 ✅
