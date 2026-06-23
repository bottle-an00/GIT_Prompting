"""실험 러너: baseline+11기법 x 테스트케이스 x 모델 전수 실행.

핵심 불변식: 매 트라이얼은 그 함수 호출 안에서만 새로운 messages 리스트를
생성한다. 이전 트라이얼의 메시지나 응답을 어떤 형태로도 재사용/누적하지 않는다.
이는 Anthropic API가 stateless이기 때문에 자연스럽게 보장되지만, 구현 실수로
리스트를 외부에서 공유하면 깨질 수 있으므로 테스트로 명시적으로 검증한다.
"""

import time
from dataclasses import dataclass

import anthropic

from experiment.metrics import judge_pass, token_value_ratio
from experiment.tasks import TASK_PROMPT_TEMPLATE
from techniques import TECHNIQUES
from techniques.base import TechniqueOutput

SONNET_MODEL = "claude-sonnet-4-6"
HAIKU_MODEL = "claude-haiku-4-5-20251001"
DEFAULT_MAX_TOKENS = 512
MAX_RETRIES = 2
RETRY_BASE_DELAY_SECONDS = 1


def _derive_base_instruction() -> str:
    """experiment.tasks.TASK_PROMPT_TEMPLATE에서 지시문 부분만 추출한다.

    TASK_PROMPT_TEMPLATE은 "{config_text}"가 채워지면 완성된 프롬프트가 되는
    템플릿이다. 러너는 각 기법(technique)이 지시문과 데이터를 독립적으로
    다루도록(예: positional_bias는 데이터를 먼저, xml_tags는 각각 별도 태그로
    감싼다) base_instruction과 context를 분리해서 넘겨야 하므로, 템플릿을
    "{config_text}" 기준으로 split하여 지시문 prefix만 뽑아낸다.

    이렇게 하면 태스크 지시문 텍스트의 단일 진실 공급원(source of truth)은
    오직 tasks.py의 TASK_PROMPT_TEMPLATE 하나가 되고, runner.py는 이를
    중복 정의하지 않고 파생(derive)만 한다.
    """
    prefix = TASK_PROMPT_TEMPLATE.split("{config_text}")[0]
    return prefix.rstrip(": \n")


BASE_INSTRUCTION = _derive_base_instruction()


@dataclass
class TrialResult:
    model: str
    technique: str
    test_case_id: str
    passed: bool
    input_tokens: int
    output_tokens: int
    elapsed_seconds: float
    token_value: int
    request_prompt: str
    response_text: str
    error: str | None = None


def run_single_trial(
    *,
    client: "anthropic.Anthropic",
    model: str,
    technique_name,
    test_case: dict,
) -> TrialResult:
    """단일 (model, technique, test_case) 조합을 독립적으로 API 호출하여 채점한다.

    technique_name은 TECHNIQUES 레지스트리의 문자열 키이거나(운영 경로),
    callable 자체(테스트 경로)일 수 있다.
    """
    if callable(technique_name):
        technique_fn = technique_name
        technique_label = getattr(technique_name, "__name__", "technique")
    else:
        technique_fn = TECHNIQUES[technique_name]
        technique_label = technique_name

    context = {"config_text": test_case["config_text"]}

    technique_output: TechniqueOutput = technique_fn(BASE_INSTRUCTION, context)

    # 이 트라이얼만을 위한 새 messages 리스트. 다른 트라이얼과 절대 공유하지 않는다.
    messages = [{"role": "user", "content": technique_output.prompt}]
    if technique_output.prefill:
        messages.append({"role": "assistant", "content": technique_output.prefill})

    call_kwargs = {
        "model": model,
        "max_tokens": DEFAULT_MAX_TOKENS,
        "messages": messages,
    }
    if technique_output.system:
        call_kwargs["system"] = technique_output.system
    call_kwargs.update(technique_output.extra_params)

    start = time.monotonic()
    error = None
    response_text = ""
    input_tokens = 0
    output_tokens = 0
    try:
        # 일시적 오류(429 rate limit, 네트워크 일시 장애 등)에 대해 같은
        # messages 리스트로 최대 MAX_RETRIES회 재시도한다. messages는 이
        # 트라이얼 전용으로 위에서 이미 생성되었으므로 재시도 간에 재사용해도
        # 다른 트라이얼과 공유되지 않는다(트라이얼 격리 불변식 유지).
        last_exc = None
        response = None
        for attempt in range(MAX_RETRIES + 1):
            try:
                response = client.messages.create(**call_kwargs)
                last_exc = None
                break
            except Exception as exc:  # 일시적 오류일 수 있으므로 재시도
                last_exc = exc
                if attempt < MAX_RETRIES:
                    time.sleep(RETRY_BASE_DELAY_SECONDS * (2**attempt))
        if last_exc is not None:
            raise last_exc

        response_text = "".join(
            block.text for block in response.content if hasattr(block, "text")
        )
        input_tokens = response.usage.input_tokens
        output_tokens = response.usage.output_tokens
    except Exception as exc:  # 재시도 모두 실패 시 해당 트라이얼만 실패 처리
        error = str(exc)
    elapsed = time.monotonic() - start

    passed = judge_pass(response_text, test_case["expected"]) if error is None else False
    value_ratio = token_value_ratio(input_tokens, passed)

    return TrialResult(
        model=model,
        technique=technique_label,
        test_case_id=test_case["id"],
        passed=passed,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        elapsed_seconds=elapsed,
        token_value=value_ratio,
        request_prompt=technique_output.prompt,
        response_text=response_text,
        error=error,
    )


def run_all_trials(
    *,
    client: "anthropic.Anthropic",
    models: list[str],
    techniques: dict,
    test_cases: list[dict],
) -> list[TrialResult]:
    """모든 (model, technique, test_case) 조합을 순서대로 독립 실행한다."""
    results = []
    for model in models:
        for technique_name, technique_fn in techniques.items():
            for test_case in test_cases:
                result = run_single_trial(
                    client=client,
                    model=model,
                    technique_name=technique_fn,
                    test_case=test_case,
                )
                # technique 이름이 함수로 전달된 경로(테스트용)와 레지스트리 경로
                # 모두에서 결과의 technique 필드는 사람이 읽을 이름이어야 한다.
                result.technique = technique_name
                results.append(result)
    return results


def main() -> None:
    import os

    from dotenv import load_dotenv

    from experiment.logger import ResultLogger
    from experiment.tasks import TEST_CASES

    load_dotenv()
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("ANTHROPIC_API_KEY가 설정되지 않았습니다. .env 파일을 확인해주세요.")
        return

    client = anthropic.Anthropic(api_key=api_key)
    models = [SONNET_MODEL, HAIKU_MODEL]

    results = run_all_trials(
        client=client, models=models, techniques=TECHNIQUES, test_cases=TEST_CASES
    )

    with ResultLogger("results/results.csv", "results/conversations.jsonl") as logger:
        for r in results:
            logger.log_trial(
                model=r.model,
                technique=r.technique,
                test_case_id=r.test_case_id,
                passed=r.passed,
                input_tokens=r.input_tokens,
                output_tokens=r.output_tokens,
                elapsed_seconds=r.elapsed_seconds,
                token_value_ratio=r.token_value,
                request_prompt=r.request_prompt,
                response_text=r.response_text,
                error=r.error,
            )
    print(f"완료: {len(results)}개 트라이얼 결과가 results/ 에 저장되었습니다.")


if __name__ == "__main__":
    main()
