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
