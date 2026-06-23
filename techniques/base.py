"""모든 기법 모듈이 공유하는 출력 타입."""

from dataclasses import dataclass, field


@dataclass
class TechniqueOutput:
    """기법 적용 후 API 호출에 필요한 모든 요소."""

    prompt: str
    system: str | None = None
    prefill: str | None = None
    extra_params: dict = field(default_factory=dict)
