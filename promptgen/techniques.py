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
