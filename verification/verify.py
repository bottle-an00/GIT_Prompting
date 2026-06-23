"""results.csv를 보고서 주장(claims.py)과 비교해 일치/불일치를 자동 판정."""

import csv
from collections import defaultdict

from verification.claims import CLAIMS


def aggregate_by_technique(csv_path: str) -> dict:
    """(model, technique) 별로 pass_rate와 평균 토큰 수를 집계한다."""
    buckets = defaultdict(list)
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            key = (row["model"], row["technique"])
            buckets[key].append(row)

    result = {}
    for key, rows in buckets.items():
        passed_count = sum(1 for r in rows if r["passed"] == "True")
        pass_rate = passed_count / len(rows)
        avg_input_tokens = sum(int(r["input_tokens"]) for r in rows) / len(rows)
        error_count = sum(1 for r in rows if r.get("error"))
        result[key] = {
            "pass_rate": pass_rate,
            "avg_input_tokens": avg_input_tokens,
            "trial_count": len(rows),
            "error_rate": error_count / len(rows),
            "error_count": error_count,
        }
    return result


def generate_report(csv_path: str, report_path: str) -> None:
    """기법별로 보고서 주장 vs 실측 결과를 비교한 마크다운 리포트를 생성한다."""
    agg = aggregate_by_technique(csv_path)

    models = sorted({model for (model, _technique) in agg.keys()})

    sample_size = next(iter(agg.values()))["trial_count"] if agg else 0

    lines = ["# 보고서 주장 vs 실측 결과 검증 리포트", ""]
    lines.append(
        f"> **주의:** 각 (모델, 기법) 조건은 소규모 샘플(N={sample_size})을 기반으로 합니다. "
        f"단 하나의 테스트케이스 결과가 바뀌어도 Pass@1이 약 {100 / sample_size:.0f}%p 변동하므로, "
        "아래 \"일치\"/\"불일치\" 판정은 통계적으로 확정된 결론이 아니라 참고용 신호로 해석해야 합니다."
        if sample_size else
        "> **주의:** 집계된 데이터가 없습니다."
    )
    lines.append("")

    for model in models:
        lines.append(f"## 모델: {model}")
        lines.append("")
        lines.append("| 기법 | 보고서 주장 | baseline Pass@1 | 기법 Pass@1 | 판정 |")
        lines.append("|---|---|---|---|---|")

        baseline_key = (model, "baseline")
        if baseline_key not in agg:
            lines.append("| (baseline 데이터 없음) | - | - | - | 판단보류(데이터 없음) |")
            lines.append("")
            continue
        baseline_stats = agg[baseline_key]

        for technique_name, claim in CLAIMS.items():
            treated_key = (model, technique_name)
            if treated_key not in agg:
                lines.append(
                    f"| {technique_name} | {claim['claim_text']} | "
                    f"{baseline_stats['pass_rate']:.2f} | - | 판단보류(데이터 없음) |"
                )
                continue
            treated_stats = agg[treated_key]
            is_consistent = claim["check"](
                baseline_stats["pass_rate"],
                treated_stats["pass_rate"],
                baseline_stats["avg_input_tokens"],
                treated_stats["avg_input_tokens"],
            )
            verdict = "일치" if is_consistent else "불일치"
            if treated_stats["error_count"] > 0:
                verdict += f" (⚠ API 오류 {treated_stats['error_count']}건 포함, 참고용)"
            lines.append(
                f"| {technique_name} | {claim['claim_text']} | "
                f"{baseline_stats['pass_rate']:.2f} | {treated_stats['pass_rate']:.2f} | {verdict} |"
            )
        lines.append("")

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main() -> None:
    generate_report("results/results.csv", "results/verification_report.md")
    print("검증 리포트가 results/verification_report.md 에 저장되었습니다.")


if __name__ == "__main__":
    main()
