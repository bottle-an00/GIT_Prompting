"""CustomTkinter 메인 앱 — 자동 프롬프트 생성 툴."""

import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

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

        self._workspace_status.configure(text="로드 중...", text_color="gray")

        def run():
            try:
                info = scan_workspace(path)
                status = check_claude_files(path)
                context = info.build_context_string()

                parts = [f"✅ {len(info.collected_files)}개 파일 수집"]
                if not status["claude_md"]:
                    parts.append("⚠ CLAUDE.md 없음")
                if not status["skill_md"]:
                    parts.append("⚠ SKILL 없음")

                def _update():
                    self._workspace_context = context
                    self._workspace_status.configure(
                        text="\n".join(parts),
                        text_color="lightgreen" if status["claude_md"] else "orange",
                    )
                    self._update_env_check(status)
                self.after(0, _update)
            except NotADirectoryError:
                self.after(0, lambda: self._workspace_status.configure(
                    text="❌ 유효하지 않은 경로", text_color="red"
                ))
            except Exception as e:
                self.after(0, lambda: self._workspace_status.configure(
                    text=f"❌ 오류: {e}", text_color="red"
                ))

        threading.Thread(target=run, daemon=True).start()

    def _refresh_models(self):
        self._model_status.configure(text="조회 중...", text_color="gray")

        def run():
            try:
                models = list_models()
                if models:
                    def _update():
                        self._model_menu.configure(values=models)
                        if self._model_var.get() not in models:
                            self._model_var.set(models[0])
                        self._model_status.configure(text=f"{len(models)}개 모델", text_color="lightgreen")
                    self.after(0, _update)
                else:
                    self.after(0, lambda: self._model_status.configure(text="모델 없음", text_color="orange"))
            except OllamaConnectionError:
                self.after(0, lambda: self._model_status.configure(text="❌ Ollama 연결 실패", text_color="red"))

        threading.Thread(target=run, daemon=True).start()

    # ── 메인 탭 ───────────────────────────────────────────────────────────
    def _build_main(self):
        self._tabview = ctk.CTkTabview(self)
        self._tabview.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        self._tabview.add("프롬프트 생성")
        self._tabview.add("CLAUDE.md / SKILL.md")

        self._build_tab1(self._tabview.tab("프롬프트 생성"))
        self._build_tab2(self._tabview.tab("CLAUDE.md / SKILL.md"))

    # ── 탭 1 ──────────────────────────────────────────────────────────────
    def _build_tab1(self, tab):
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

        ctk.CTkLabel(tab, text="Step 2: 원본 프롬프트 입력", font=ctk.CTkFont(size=13, weight="bold")).pack(
            anchor="w", padx=5, pady=(6, 2)
        )
        self._prompt_input = ctk.CTkTextbox(tab, height=90)
        self._prompt_input.pack(fill="x", padx=5, pady=(0, 6))
        self._prompt_input.insert("1.0", "예: 이 Python 코드를 리팩터링해줘. 가독성을 높이고 중복을 제거해줘.")

        self._gen_btn = ctk.CTkButton(
            tab, text="생성하기", height=36, font=ctk.CTkFont(size=13, weight="bold"),
            command=self._generate_prompt,
        )
        self._gen_btn.pack(fill="x", padx=5, pady=4)

        self._tab1_status = ctk.CTkLabel(tab, text="", text_color="orange")
        self._tab1_status.pack(anchor="w", padx=5)

        ctk.CTkLabel(tab, text="결과: 최적화된 프롬프트", font=ctk.CTkFont(size=13, weight="bold")).pack(
            anchor="w", padx=5, pady=(6, 2)
        )
        self._result_box = ctk.CTkTextbox(tab, height=160, state="disabled")
        self._result_box.pack(fill="both", expand=True, padx=5, pady=(0, 4))

        btn_row = ctk.CTkFrame(tab, fg_color="transparent")
        btn_row.pack(fill="x", padx=5, pady=4)
        ctk.CTkButton(btn_row, text="⬇ 결과 복사", command=self._copy_result).pack(side="left", padx=(0, 4))
        ctk.CTkButton(btn_row, text="💾 파일로 저장", command=self._save_result).pack(side="left")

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
                for chunk in generate_stream(
                    model=self._model_var.get(),
                    system_prompt=system_prompt,
                    user_prompt=original,
                ):
                    self._stream_to_box(self._result_box, chunk)
                self.after(0, lambda: self._tab1_status.configure(
                    text="✅ 생성 완료", text_color="lightgreen"
                ))
            except OllamaConnectionError as e:
                self.after(0, lambda: self._tab1_status.configure(
                    text=f"❌ {e}", text_color="red"
                ))
            except Exception as e:
                self.after(0, lambda: self._tab1_status.configure(
                    text=f"❌ 오류: {e}", text_color="red"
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
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
            except OSError as e:
                messagebox.showerror("저장 오류", f"파일을 저장할 수 없습니다:\n{e}")

    # ── 탭 2 ──────────────────────────────────────────────────────────────
    def _build_tab2(self, tab):
        ctk.CTkLabel(tab, text="환경 체크", font=ctk.CTkFont(size=13, weight="bold")).pack(
            anchor="w", padx=5, pady=(8, 4)
        )
        self._env_claude = ctk.CTkLabel(tab, text="CLAUDE.md: 확인 전", text_color="gray")
        self._env_claude.pack(anchor="w", padx=5)
        self._env_skill = ctk.CTkLabel(tab, text="SKILL: 확인 전", text_color="gray")
        self._env_skill.pack(anchor="w", padx=5, pady=(0, 8))

        ctk.CTkFrame(tab, height=1, fg_color="gray30").pack(fill="x", padx=5, pady=4)

        ctk.CTkLabel(tab, text="CLAUDE.md 생성", font=ctk.CTkFont(size=13, weight="bold")).pack(
            anchor="w", padx=5, pady=(6, 2)
        )
        self._claude_desc = ctk.CTkTextbox(tab, height=70)
        self._claude_desc.pack(fill="x", padx=5, pady=(0, 4))
        self._claude_desc.insert("1.0", "프로젝트를 설명해주세요...")

        self._claude_gen_btn = ctk.CTkButton(
            tab, text="CLAUDE.md 생성하기", command=self._generate_claude_md
        )
        self._claude_gen_btn.pack(fill="x", padx=5, pady=(0, 4))

        self._claude_status = ctk.CTkLabel(tab, text="", text_color="gray")
        self._claude_status.pack(anchor="w", padx=5)

        self._claude_result = ctk.CTkTextbox(tab, height=120, state="disabled")
        self._claude_result.pack(fill="x", padx=5, pady=(2, 2))

        ctk.CTkButton(
            tab, text="💾 CLAUDE.md 저장",
            command=lambda: self._save_box(self._claude_result, "CLAUDE.md", [("Markdown", "*.md")])
        ).pack(anchor="w", padx=5, pady=2)

        ctk.CTkFrame(tab, height=1, fg_color="gray30").pack(fill="x", padx=5, pady=8)

        ctk.CTkLabel(tab, text="SKILL.md 생성", font=ctk.CTkFont(size=13, weight="bold")).pack(
            anchor="w", padx=5, pady=(0, 2)
        )
        self._skill_desc = ctk.CTkTextbox(tab, height=70)
        self._skill_desc.pack(fill="x", padx=5, pady=(0, 4))
        self._skill_desc.insert("1.0", "만들 스킬을 설명해주세요...")

        self._skill_gen_btn = ctk.CTkButton(
            tab, text="SKILL.md 생성하기", command=self._generate_skill_md
        )
        self._skill_gen_btn.pack(fill="x", padx=5, pady=(0, 4))

        self._skill_status = ctk.CTkLabel(tab, text="", text_color="gray")
        self._skill_status.pack(anchor="w", padx=5)

        self._skill_result = ctk.CTkTextbox(tab, height=120, state="disabled")
        self._skill_result.pack(fill="both", expand=True, padx=5, pady=(2, 2))

        ctk.CTkButton(
            tab, text="💾 SKILL.md 저장",
            command=lambda: self._save_box(self._skill_result, "skill.md", [("Markdown", "*.md")])
        ).pack(anchor="w", padx=5, pady=2)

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
            except Exception as e:
                self.after(0, lambda: self._claude_status.configure(text=f"❌ 오류: {e}", text_color="red"))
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
            except Exception as e:
                self.after(0, lambda: self._skill_status.configure(text=f"❌ 오류: {e}", text_color="red"))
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
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(text)
            except OSError as e:
                messagebox.showerror("저장 오류", f"파일을 저장할 수 없습니다:\n{e}")


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
