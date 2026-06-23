"""기법: 입출력 예시 2~3개를 제공해 형식을 학습시킴."""

from techniques.base import TechniqueOutput

EXAMPLES = (
    "<example>\n"
    "입력: host=10.0.0.1\\nport=80\n"
    '출력: {"host": "10.0.0.1", "port": 80}\n'
    "</example>\n"
    "<example>\n"
    "입력: server: { host: example.com, port: 443 }\n"
    '출력: {"host": "example.com", "port": 443}\n'
    "</example>\n"
)


def apply(base_instruction: str, context: dict) -> TechniqueOutput:
    config_text = context["config_text"]
    prompt = f"{EXAMPLES}{base_instruction}: {config_text}"
    return TechniqueOutput(prompt=prompt)
