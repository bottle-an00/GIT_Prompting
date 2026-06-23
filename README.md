# Claude Code 프롬프팅 기법 실험 프레임워크

11개 프롬프팅 기법(다중 계층 컨텍스트, XML 태그, 위치 편향 정렬, Prefilling,
Extended Thinking, Plan Mode, 자가 검증 루프, Few-shot, Role Prompting,
Plain CoT, 마크다운 헤더)을 Claude Sonnet/Haiku 두 모델에서 baseline과
비교 실험하고, 결과를 근거로 프롬프트를 토큰 효율적으로 재작성하는 도구입니다.

## 설치

```bash
pip install -r requirements.txt
cp .env.example .env  # ANTHROPIC_API_KEY 입력
```

## 실행

```bash
python -m experiment.runner          # 실험 실행 (Sonnet+Haiku 전수)
python -m verification.verify        # 보고서 주장과 실측 비교 리포트 생성
python -m optimizer.cli "원본 프롬프트"  # 프롬프트 최적화
```

## 테스트

```bash
python -m pytest tests/ -v
```
