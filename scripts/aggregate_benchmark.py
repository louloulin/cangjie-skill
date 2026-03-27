#!/usr/bin/env python3

import argparse
import json
import math
from datetime import datetime, timezone
from pathlib import Path


def calculate_stats(values: list[float]) -> dict:
    if not values:
        return {"mean": 0.0, "stddev": 0.0, "min": 0.0, "max": 0.0}
    n = len(values)
    mean = sum(values) / n
    if n > 1:
        variance = sum((x - mean) ** 2 for x in values) / (n - 1)
        stddev = math.sqrt(variance)
    else:
        stddev = 0.0
    return {
        "mean": round(mean, 4),
        "stddev": round(stddev, 4),
        "min": round(min(values), 4),
        "max": round(max(values), 4),
    }


def load_run_results(iteration_dir: Path) -> dict:
    results: dict[str, list] = {}
    for eval_dir in sorted(iteration_dir.glob("eval-*")):
        metadata_path = eval_dir / "eval_metadata.json"
        metadata = json.loads(metadata_path.read_text()) if metadata_path.exists() else {}
        eval_id = metadata.get("eval_id")

        for config_dir in sorted(eval_dir.iterdir()):
            if not config_dir.is_dir():
                continue
            if config_dir.name not in ("with_skill", "without_skill"):
                continue
            results.setdefault(config_dir.name, [])
            for run_dir in sorted(config_dir.glob("run-*")):
                grading_path = run_dir / "grading.json"
                timing_path = run_dir / "timing.json"
                if not grading_path.exists():
                    continue
                grading = json.loads(grading_path.read_text())
                timing = json.loads(timing_path.read_text()) if timing_path.exists() else {}
                results[config_dir.name].append(
                    {
                        "eval_id": eval_id,
                        "run_number": int(run_dir.name.split("-")[-1]),
                        "pass_rate": grading.get("summary", {}).get("pass_rate", 0.0),
                        "passed": grading.get("summary", {}).get("passed", 0),
                        "failed": grading.get("summary", {}).get("failed", 0),
                        "total": grading.get("summary", {}).get("total", 0),
                        "time_seconds": timing.get("total_duration_seconds", 0.0),
                        "tokens": timing.get("total_tokens", 0),
                        "expectations": grading.get("expectations", []),
                    }
                )
    return results


def aggregate_results(results: dict) -> dict:
    run_summary = {}
    configs = list(results.keys())
    for config in configs:
        runs = results.get(config, [])
        run_summary[config] = {
            "pass_rate": calculate_stats([r["pass_rate"] for r in runs]),
            "time_seconds": calculate_stats([r["time_seconds"] for r in runs]),
            "tokens": calculate_stats([r["tokens"] for r in runs]),
        }
    if len(configs) >= 2:
        a = run_summary[configs[0]]
        b = run_summary[configs[1]]
        run_summary["delta"] = {
            "pass_rate": f"{a['pass_rate']['mean'] - b['pass_rate']['mean']:+.2f}",
            "time_seconds": f"{a['time_seconds']['mean'] - b['time_seconds']['mean']:+.1f}",
            "tokens": f"{a['tokens']['mean'] - b['tokens']['mean']:+.0f}",
        }
    else:
        run_summary["delta"] = {"pass_rate": "+0.00", "time_seconds": "+0.0", "tokens": "+0"}
    return run_summary


def aggregate_per_eval(results: dict) -> list[dict]:
    by_eval: dict[int, dict] = {}
    for config, items in results.items():
        for item in items:
            if item["eval_id"] is None:
                continue
            entry = by_eval.setdefault(
                item["eval_id"],
                {
                    "eval_id": item["eval_id"],
                    "eval_name": item.get("eval_name") or f"eval-{item['eval_id']}",
                    "configurations": {},
                },
            )
            entry["configurations"].setdefault(config, [])
            entry["configurations"][config].append(item)

    out = []
    for eval_id in sorted(by_eval):
        entry = by_eval[eval_id]
        config_stats = {}
        for config, items in entry["configurations"].items():
            config_stats[config] = {
                "pass_rate": calculate_stats([r["pass_rate"] for r in items]),
                "time_seconds": calculate_stats([r["time_seconds"] for r in items]),
                "tokens": calculate_stats([r["tokens"] for r in items]),
            }
        if "with_skill" in config_stats and "without_skill" in config_stats:
            config_stats["delta"] = {
                "pass_rate": round(
                    config_stats["with_skill"]["pass_rate"]["mean"]
                    - config_stats["without_skill"]["pass_rate"]["mean"],
                    4,
                ),
                "time_seconds": round(
                    config_stats["with_skill"]["time_seconds"]["mean"]
                    - config_stats["without_skill"]["time_seconds"]["mean"],
                    4,
                ),
                "tokens": round(
                    config_stats["with_skill"]["tokens"]["mean"]
                    - config_stats["without_skill"]["tokens"]["mean"],
                    4,
                ),
            }
        entry["configurations"] = config_stats
        out.append(entry)
    return out


def generate_benchmark(iteration_dir: Path, skill_name: str, skill_path: str) -> dict:
    results = load_run_results(iteration_dir)
    runs = []
    for config, items in results.items():
        for item in items:
            runs.append(
                {
                    "eval_id": item["eval_id"],
                    "configuration": config,
                    "run_number": item["run_number"],
                    "result": {
                        "pass_rate": item["pass_rate"],
                        "passed": item["passed"],
                        "failed": item["failed"],
                        "total": item["total"],
                        "time_seconds": item["time_seconds"],
                        "tokens": item["tokens"],
                    },
                    "expectations": item["expectations"],
                    "notes": [],
                }
            )
    benchmark = {
        "metadata": {
            "skill_name": skill_name,
            "skill_path": skill_path,
            "executor_model": "<model-name>",
            "analyzer_model": "<model-name>",
            "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "evals_run": sorted({r["eval_id"] for r in runs}),
            "runs_per_configuration": 1,
        },
        "runs": runs,
        "run_summary": aggregate_results(results),
        "per_eval": aggregate_per_eval(results),
        "notes": [],
    }
    return benchmark


def generate_markdown(benchmark: dict) -> str:
    run_summary = benchmark["run_summary"]
    configs = [k for k in run_summary if k != "delta"]
    a = configs[0]
    b = configs[1]
    a_s = run_summary[a]
    b_s = run_summary[b]
    delta = run_summary["delta"]
    lines = [
        f"# Skill Benchmark: {benchmark['metadata']['skill_name']}",
        "",
        f"**Model**: {benchmark['metadata']['executor_model']}",
        f"**Date**: {benchmark['metadata']['timestamp']}",
        f"**Evals**: {', '.join(map(str, benchmark['metadata']['evals_run']))} ({benchmark['metadata']['runs_per_configuration']} runs each per configuration)",
        "",
        "## Summary",
        "",
        f"| Metric | {a.replace('_', ' ').title()} | {b.replace('_', ' ').title()} | Delta |",
        "|--------|------------|---------------|-------|",
        f"| Pass Rate | {a_s['pass_rate']['mean']*100:.0f}% ± {a_s['pass_rate']['stddev']*100:.0f}% | {b_s['pass_rate']['mean']*100:.0f}% ± {b_s['pass_rate']['stddev']*100:.0f}% | {delta['pass_rate']} |",
        f"| Time | {a_s['time_seconds']['mean']:.1f}s ± {a_s['time_seconds']['stddev']:.1f}s | {b_s['time_seconds']['mean']:.1f}s ± {b_s['time_seconds']['stddev']:.1f}s | {delta['time_seconds']}s |",
        f"| Tokens | {a_s['tokens']['mean']:.0f} ± {a_s['tokens']['stddev']:.0f} | {b_s['tokens']['mean']:.0f} ± {b_s['tokens']['stddev']:.0f} | {delta['tokens']} |",
    ]

    per_eval = benchmark.get("per_eval", [])
    if per_eval:
        lines.extend(
            [
                "",
                "## Per Eval",
                "",
                "| Eval | With Skill | Without Skill | Delta |",
                "|------|------------|---------------|-------|",
            ]
        )
        for entry in per_eval:
            with_skill = entry["configurations"].get("with_skill", {})
            without_skill = entry["configurations"].get("without_skill", {})
            diff = entry["configurations"].get("delta", {})
            with_text = (
                f"{with_skill.get('pass_rate', {}).get('mean', 0.0)*100:.0f}% / "
                f"{with_skill.get('time_seconds', {}).get('mean', 0.0):.1f}s"
            )
            without_text = (
                f"{without_skill.get('pass_rate', {}).get('mean', 0.0)*100:.0f}% / "
                f"{without_skill.get('time_seconds', {}).get('mean', 0.0):.1f}s"
            )
            delta_text = (
                f"{diff.get('pass_rate', 0.0):+,.2f} / "
                f"{diff.get('time_seconds', 0.0):+,.1f}s"
            )
            lines.append(
                f"| {entry['eval_id']} `{entry['eval_name']}` | {with_text} | {without_text} | {delta_text} |"
            )

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("iteration_dir", type=Path)
    parser.add_argument("--skill-name", default="cangjie")
    parser.add_argument("--skill-path", default="")
    args = parser.parse_args()

    benchmark = generate_benchmark(args.iteration_dir, args.skill_name, args.skill_path)
    benchmark_path = args.iteration_dir / "benchmark.json"
    benchmark_path.write_text(json.dumps(benchmark, ensure_ascii=False, indent=2) + "\n")
    (args.iteration_dir / "benchmark.md").write_text(generate_markdown(benchmark) + "\n")
    print(f"Generated: {benchmark_path}")
    print(f"Generated: {args.iteration_dir / 'benchmark.md'}")
    print("\nSummary:")
    print(f"  With Skill: {benchmark['run_summary']['with_skill']['pass_rate']['mean']*100:.1f}% pass rate")
    print(f"  Without Skill: {benchmark['run_summary']['without_skill']['pass_rate']['mean']*100:.1f}% pass rate")
    print(f"  Delta:         {benchmark['run_summary']['delta']['pass_rate']}")


if __name__ == "__main__":
    main()
