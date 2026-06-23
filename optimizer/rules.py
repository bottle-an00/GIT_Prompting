"""results.csv에서 효과가 검증된 기법만 골라 최적화 규칙으로 채택."""

from verification.verify import aggregate_by_technique


def derive_recommended_rules(csv_path: str) -> dict:
    """토큰을 줄이면서 Pass@1을 유지/향상시킨 기법만 규칙으로 반환한다.

    여러 모델 데이터가 있으면 모델별로 평균을 내어 baseline과 비교한다.
    """
    agg = aggregate_by_technique(csv_path)

    baseline_keys = [k for k in agg if k[1] == "baseline"]
    if not baseline_keys:
        return {}

    baseline_pass_rate = sum(agg[k]["pass_rate"] for k in baseline_keys) / len(baseline_keys)
    baseline_tokens = sum(agg[k]["avg_input_tokens"] for k in baseline_keys) / len(baseline_keys)

    technique_names = {k[1] for k in agg if k[1] != "baseline"}

    rules = {}
    for technique in technique_names:
        keys = [k for k in agg if k[1] == technique]
        pass_rate = sum(agg[k]["pass_rate"] for k in keys) / len(keys)
        tokens = sum(agg[k]["avg_input_tokens"] for k in keys) / len(keys)

        token_savings_pct = (baseline_tokens - tokens) / baseline_tokens * 100
        pass_rate_delta = pass_rate - baseline_pass_rate

        if token_savings_pct > 0 and pass_rate_delta >= 0:
            rules[technique] = {
                "token_savings_pct": round(token_savings_pct, 1),
                "pass_rate_delta": round(pass_rate_delta, 3),
            }
    return rules
