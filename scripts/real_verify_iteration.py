#!/usr/bin/env python3

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from run_production_verification import (
    extract_result,
    extract_tool_evidence,
    load_jsonl,
    read_evals,
    score_expectations,
    write_json,
)


def main():
    if len(sys.argv) != 2:
        print("Usage: real_verify_iteration.py <iteration-dir>")
        sys.exit(1)

    iteration_dir = Path(sys.argv[1]).resolve()
    repo_root = Path(__file__).resolve().parents[3]
    evals = read_evals(repo_root / "skills" / "cangjie" / "evals" / "evals.json")
    timestamp = datetime.now(timezone.utc).isoformat()
    summary_rows = []

    for case in evals:
        for configuration in ["with_skill", "without_skill"]:
            run_root = iteration_dir / case.slug / configuration
            for run_dir in sorted(run_root.glob("run-*")):
                outputs_dir = run_dir / "outputs"
                raw_path = outputs_dir / "raw.jsonl"
                if not raw_path.exists():
                    continue

                events = load_jsonl(raw_path)
                result = extract_result(events)
                if not result:
                    continue

                result_text = result.get("result", "")
                outputs_dir.mkdir(parents=True, exist_ok=True)
                (outputs_dir / "response.md").write_text(result_text.rstrip() + "\n")

                timing = {
                    "total_tokens": result.get("usage", {}).get("input_tokens", 0)
                    + result.get("usage", {}).get("output_tokens", 0),
                    "duration_ms": result.get("duration_ms", 0),
                    "total_duration_seconds": round((result.get("duration_ms", 0) or 0) / 1000, 3),
                    "timestamp": timestamp,
                }
                write_json(run_dir / "timing.json", timing)

                evidence = extract_tool_evidence(events)
                write_json(run_dir / "tool_evidence.json", evidence)

                expectations = score_expectations(case, result_text)
                passed_count = sum(1 for item in expectations if item["passed"])
                summary = {
                    "passed": passed_count,
                    "failed": len(expectations) - passed_count,
                    "total": len(expectations),
                    "pass_rate": round(passed_count / len(expectations), 4),
                }
                write_json(run_dir / "grading.json", {"expectations": expectations, "summary": summary})

                summary_rows.append(
                    {
                        "eval_id": case.eval_id,
                        "configuration": configuration,
                        "run_number": int(run_dir.name.split("-")[-1]),
                        "pass_rate": summary["pass_rate"],
                        "duration_ms": timing["duration_ms"],
                        "docs_hit_count": evidence["docs_hit_count"],
                        "skill_bundle_hit_count": evidence["skill_bundle_hit_count"],
                        "skill_invocation_count": evidence["skill_invocation_count"],
                        "skill_context_present": evidence["skill_context_present"],
                    }
                )

    write_json(iteration_dir / "verification-summary.json", {"generated_at": timestamp, "runs": summary_rows})


if __name__ == "__main__":
    main()
