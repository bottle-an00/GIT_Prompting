# 자동 프롬프트 생성 툴 디자인 스펙

**작성일:** 2026-06-24  
**상태:** 승인됨

---

## 1. 개요

Ollama API를 활용하여 ClaudeCode에 입력할 프롬프트를 자동 생성하는 Streamlit 기반 웹 UI 툴.  
앱 로드 시 작업 디렉토리 경로를 입력받아, Python이 해당 디렉토리를 탐색하고 파일 내용을 Ollama 컨텍스트로 제공한다.  
사용자가 프롬프팅 기법을 선택하고 원본 프롬프트를 입력하면, Ollama가 선택된 기법을 적용한 최적화 프롬프트를 생성한다.  
별도 탭에서 CLAUDE.md / SKILL.md 파일의 존재 여부를 체크하고, 없을 경우 생성을 추천한다.

---

## 2. 기능 명세

### 기능 0: 작업 디렉토리 설정 (앱 공통)

| 항목 | 내용 |
|------|------|
| 위치 | 앱 사이드바 상단 |
| 입력 | 작업 디렉토리 절대 경로 텍스트 필드 (기본값: 현재 실행 디렉토리) |
| 처리 | Python `os.walk()`로 디렉토리 탐색, README.md / requirements.txt / 주요 소스 파일 내용 수집 |
| 역할 | 수집된 파일 내용을 Ollama 프롬프트 컨텍스트로 제공 (Python이 눈, Ollama가 뇌) |
| 에러 | 유효하지 않은 경로 입력 시 경고 표시 |

### 기능 1: 프롬프트 생성 (탭 1)

| 항목 | 내용 |
|------|------|
| 입력 | 원본 프롬프트 텍스트, 선택된 프롬프팅 기법(1개 이상), Ollama 모델명 |
| 처리 | 선택된 기법들의 시스템 프롬프트를 조합하여 Ollama에 전송 |
| 출력 | 기법이 적용된 최적화 프롬프트 텍스트 |
| 부가 기능 | 결과 복사 버튼, 결과 다운로드 버튼(.txt) |

**프롬프팅 기법 목록 (11개):**
1. 다중 계층 컨텍스트 (Multilayer Context)
2. XML 태그 (XML Tags)
3. 위치 편향 정렬 (Positional Bias)
4. Prefilling
5. Extended Thinking
6. Plan Mode
7. 자가 검증 루프 (Self Verification)
8. Few-shot
9. Role Prompting
10. Plain CoT (Chain of Thought)
11. 마크다운 헤더 (Markdown Headers)

**기법 선택 UI:** 버튼 형태로 11개 전체 표시, 클릭 시 토글(선택/해제), 복수 선택 가능

### 기능 2: CLAUDE.md / SKILL.md 관리 (탭 2)

| 항목 | 내용 |
|------|------|
| 환경 체크 | 작업 디렉토리 설정 후 해당 경로에서 `CLAUDE.md`, `.claude/` 내 스킬 파일 존재 여부 탐지 |
| 없을 경우 | 경고 배너 표시 + 생성 추천 |
| 있을 경우 | "이미 존재함" 안내 + 덮어쓰기 선택 옵션 |
| 생성 | 프로젝트 설명 입력 → Ollama가 파일 내용 생성 |
| 출력 | 생성된 파일 내용 화면 표시 + 복사 버튼 + 다운로드 버튼 |

---

## 3. 아키텍처

```
GIT_Prompting/
├── promptgen/
│   ├── __init__.py
│   ├── app.py                  # Streamlit 메인 앱 (탭 1 + 탭 2)
│   ├── ollama_client.py        # Ollama API 연동 (모델 목록 조회, 생성 요청)
│   ├── workspace.py            # 작업 디렉토리 탐색 및 파일 내용 수집
│   ├── generators/
│   │   ├── __init__.py
│   │   ├── prompt_gen.py       # 기법 적용 프롬프트 생성 로직
│   │   ├── claude_md.py        # CLAUDE.md 내용 생성 로직
│   │   └── skill_md.py         # SKILL.md 내용 생성 로직
│   └── techniques.py           # 11개 기법 메타데이터 (이름, 설명, 시스템 프롬프트 조각)
└── requirements.txt            # streamlit, ollama 패키지 추가
```

### 컴포넌트 역할

| 컴포넌트 | 역할 |
|----------|------|
| `app.py` | UI 렌더링, 상태 관리(st.session_state), 탭 라우팅, 사이드바 작업 디렉토리 입력 |
| `workspace.py` | 작업 디렉토리 탐색(os.walk), 주요 파일 내용 수집, CLAUDE.md/SKILL.md 존재 여부 체크 |
| `ollama_client.py` | Ollama REST API 호출, 모델 목록 조회, 스트리밍 응답 처리 |
| `techniques.py` | 11개 기법 메타데이터 및 각 기법의 Ollama 지시 프롬프트 정의 |
| `generators/prompt_gen.py` | 선택된 기법 조합으로 시스템 프롬프트 구성 후 Ollama 호출 |
| `generators/claude_md.py` | CLAUDE.md 생성을 위한 Ollama 프롬프트 구성 및 호출 |
| `generators/skill_md.py` | SKILL.md 생성을 위한 Ollama 프롬프트 구성 및 호출 |

---

## 4. 데이터 흐름

### 앱 로드 시 (공통)

```
사용자가 사이드바에서 작업 디렉토리 경로 입력
        ↓
workspace.py → os.walk()로 디렉토리 탐색
        ↓
README.md, requirements.txt, 주요 소스 파일 내용 수집
        ↓
st.session_state['workspace_context'] 저장
        ↓
CLAUDE.md / SKILL.md 존재 여부 체크 결과 저장
```

### 탭 1: 프롬프트 생성

```
사용자 기법 선택 (버튼 클릭)
        ↓
st.session_state['selected_techniques'] 업데이트
        ↓
원본 프롬프트 텍스트 입력
        ↓
Ollama 모델 선택 (드롭다운, ollama_client로 목록 조회)
        ↓
[생성하기] 버튼 클릭
        ↓
generators/prompt_gen.py → 기법 조합 시스템 프롬프트 구성
        ↓
ollama_client.py → Ollama API 호출 (스트리밍)
        ↓
결과 텍스트 화면 표시 + 복사/다운로드 버튼
```

### 탭 2: CLAUDE.md / SKILL.md

```
workspace_context에서 환경 체크 결과 읽기
        ↓
CLAUDE.md / SKILL.md 존재 여부 표시
        ↓
없으면 경고 + [생성하기] 버튼 활성화
        ↓
프로젝트 설명 입력
        ↓
ollama_client.py → Ollama API 호출
        ↓
결과 표시 + 복사/다운로드 버튼
```

---

## 5. 에러 처리

| 상황 | 처리 방식 |
|------|----------|
| 유효하지 않은 작업 디렉토리 경로 | 사이드바에 경고 표시, 탐색 중단 |
| Ollama 서버 미실행 | 앱 상단에 연결 실패 경고 배너 표시 |
| 모델 목록 조회 실패 | 수동 입력 텍스트 필드로 폴백 |
| 기법 미선택 시 생성 시도 | "기법을 1개 이상 선택해주세요" 경고 |
| 원본 프롬프트 미입력 | "프롬프트를 입력해주세요" 경고 |
| Ollama API 타임아웃 | st.error로 메시지 표시, 재시도 버튼 제공 |

---

## 6. 테스트 전략

| 테스트 대상 | 방식 |
|-------------|------|
| `workspace.py` | 임시 디렉토리로 탐색 로직, 파일 수집, 존재 여부 체크 단위 테스트 |
| `ollama_client.py` | Ollama 응답 mock으로 단위 테스트 |
| `generators/prompt_gen.py` | 기법 조합 로직 단위 테스트 (기법 1개, 복수 조합) |
| `generators/claude_md.py` | 생성 결과 형식 검증 단위 테스트 |
| `generators/skill_md.py` | 생성 결과 형식 검증 단위 테스트 |
| 환경 체크 로직 | 임시 디렉토리로 파일 존재/부재 시나리오 테스트 |
| UI 통합 | Streamlit 앱 수동 검증 |

---

## 7. 의존성 추가

```
streamlit>=1.35.0
ollama>=0.2.0
```

---

## 8. 실행 방법

```bash
# Ollama 서버 실행 (별도 터미널)
ollama serve

# Streamlit 앱 실행
streamlit run promptgen/app.py
```
