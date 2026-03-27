#!/usr/bin/env python3

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class EvalCase:
    eval_id: int
    slug: str
    prompt: str
    expectations: list[str]
    checks: list[dict]


def read_evals(evals_path: Path) -> list[EvalCase]:
    data = json.loads(evals_path.read_text())
    cases = []
    for item in data["evals"]:
        cases.append(
            EvalCase(
                eval_id=item["id"],
                slug=item.get("slug", f"eval-{item['id']}"),
                prompt=item["prompt"],
                expectations=item.get("expectations", []),
                checks=item.get("checks", []),
            )
        )
    return cases


def run_claude(cmd: list[str], cwd: Path, output_path: Path, extra_env: dict | None = None) -> int:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    if extra_env:
        env.update(extra_env)
    with output_path.open("w") as f:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            stdout=f,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
            env=env,
        )
        return proc.returncode


def load_jsonl(path: Path) -> list[dict]:
    out = []
    for line in path.read_text(errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def extract_result(events: list[dict]) -> dict:
    for event in reversed(events):
        if event.get("type") == "result":
            return event
    raise RuntimeError("No result event found")


def iter_tool_uses(events: list[dict]):
    seen: set[tuple[str, str]] = set()
    for event in events:
        if event.get("type") == "assistant":
            message = event.get("message", {})
            for item in message.get("content", []):
                if item.get("type") != "tool_use":
                    continue
                name = item.get("name", "")
                tool_input = item.get("input", {})
                key = (name, json.dumps(tool_input, ensure_ascii=False, sort_keys=True))
                if key in seen:
                    continue
                seen.add(key)
                yield name, tool_input
            continue

        if event.get("type") != "stream_event":
            continue
        stream_event = event.get("event", {})
        content_block = stream_event.get("content_block") or stream_event.get("delta", {})
        if not isinstance(content_block, dict):
            continue
        if content_block.get("type") != "tool_use":
            continue
        name = content_block.get("name", "")
        tool_input = content_block.get("input", {}) or {}
        if not tool_input:
            continue
        key = (name, json.dumps(tool_input, ensure_ascii=False, sort_keys=True))
        if key in seen:
            continue
        seen.add(key)
        yield name, tool_input


def extract_session_capabilities(events: list[dict]) -> dict:
    init_event = None
    for event in events:
        if event.get("type") == "system" and event.get("subtype") == "init":
            init_event = event
            break

    if not init_event:
        return {
            "has_skill_tool": False,
            "has_cangjie_skill": False,
            "has_cangjie_slash_command": False,
        }

    tools = init_event.get("tools", [])
    skills = init_event.get("skills", [])
    slash_commands = init_event.get("slash_commands", [])
    return {
        "has_skill_tool": "Skill" in tools,
        "has_cangjie_skill": "cangjie" in skills,
        "has_cangjie_slash_command": "cangjie" in slash_commands,
    }


def is_skill_bundle_reference(serialized: str) -> bool:
    return any(
        token in serialized
        for token in [
            ".claude/skills/cangjie/",
            "/skills/cangjie/SKILL.md",
            "/skills/cangjie/references/",
        ]
    )


def is_docs_reference(serialized: str) -> bool:
    return any(
        token in serialized
        for token in [
            "/docs/",
            "references/",
            "source_zh_cn/",
            "source_en/",
            "command_line_overview.md",
            "cjpm_manual.md",
            ".claude/skills/cangjie/",
        ]
    )


def extract_tool_evidence(events: list[dict]) -> dict:
    docs_tool_hits = []
    skill_invocations = []
    skill_bundle_hits = []
    for name, tool_input in iter_tool_uses(events):
        serialized = json.dumps(tool_input, ensure_ascii=False)
        if name == "Skill" or is_skill_bundle_reference(serialized):
            hit = {"tool": name, "input": tool_input}
            skill_bundle_hits.append(hit)
            skill_invocations.append(hit)
        if is_docs_reference(serialized):
            docs_tool_hits.append({"tool": name, "input": tool_input})

    session_capabilities = extract_session_capabilities(events)
    skill_context_present = (
        session_capabilities["has_cangjie_skill"] or session_capabilities["has_cangjie_slash_command"]
    )
    if skill_context_present:
        skill_invocations.append(
            {
                "tool": "session_init",
                "input": session_capabilities,
            }
        )
    return {
        "docs_tool_hits": docs_tool_hits,
        "docs_hit_count": len(docs_tool_hits),
        "skill_bundle_hits": skill_bundle_hits,
        "skill_bundle_hit_count": len(skill_bundle_hits),
        "skill_invocations": skill_invocations,
        "skill_invocation_count": len(skill_invocations),
        "session_capabilities": session_capabilities,
        "skill_context_present": skill_context_present,
    }


def code_block_has_chinese_comment(text: str) -> bool:
    return bool(re.search(r"//[^\n]*[\u4e00-\u9fff]+", text))


def evaluate_check(response: str, check: dict) -> bool:
    kind = check["type"]
    if kind == "contains":
        return check["token"] in response
    if kind == "any_contains":
        return any(token in response for token in check["tokens"])
    if kind == "contains_all":
        has_all = all(token in response for token in check.get("tokens", []))
        any_of = check.get("any_of", [])
        if any_of:
            return has_all and any(token in response for token in any_of)
        return has_all
    if kind == "regex":
        return bool(re.search(check["pattern"], response))
    if kind == "chinese_comment":
        return code_block_has_chinese_comment(response)
    raise ValueError(f"Unknown check type: {kind}")


def score_expectations(eval_case: EvalCase, response: str) -> list[dict]:
    scored = []
    for check in eval_case.checks:
        scored.append(
            {
                "text": check["text"],
                "passed": evaluate_check(response, check),
                "evidence": check["evidence"],
            }
        )
    return scored


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def create_with_skill_workspace(repo_root: Path, temp_root: Path, case_slug: str) -> Path:
    workdir = temp_root / f"{case_slug}-with-skill"
    workdir.mkdir(parents=True, exist_ok=True)
    (workdir / ".claude" / "skills").mkdir(parents=True, exist_ok=True)
    shutil.copytree(repo_root / "skills" / "cangjie", workdir / ".claude" / "skills" / "cangjie")
    return workdir


def create_docs_only_workspace(repo_root: Path, temp_root: Path, case_slug: str) -> Path:
    workdir = temp_root / f"{case_slug}-docs-only"
    workdir.mkdir(parents=True, exist_ok=True)
    os.symlink(repo_root / "docs", workdir / "docs")
    return workdir


@contextmanager
def hide_local_claude_skill(skill_name: str):
    skill_path = Path.home() / ".claude" / "skills" / skill_name
    backup_path = None
    try:
        if skill_path.exists() or skill_path.is_symlink():
            backup_path = Path.home() / f".{skill_name}.claude-skill.bak"
            if backup_path.exists() or backup_path.is_symlink():
                if backup_path.is_dir() and not backup_path.is_symlink():
                    shutil.rmtree(backup_path)
                else:
                    backup_path.unlink()
            skill_path.rename(backup_path)
        yield
    finally:
        if backup_path and backup_path.exists():
            if skill_path.exists() or skill_path.is_symlink():
                if skill_path.is_dir() and not skill_path.is_symlink():
                    shutil.rmtree(skill_path)
                else:
                    skill_path.unlink()
            backup_path.rename(skill_path)


@contextmanager
def temporarily_install_claude_skill(skill_name: str, source_path: Path):
    skills_root = Path.home() / ".claude" / "skills"
    skill_path = skills_root / skill_name
    backup_path = skills_root / f".{skill_name}.claude-skill.bak"
    skills_root.mkdir(parents=True, exist_ok=True)
    try:
        if backup_path.exists() or backup_path.is_symlink():
            if backup_path.is_dir() and not backup_path.is_symlink():
                shutil.rmtree(backup_path)
            else:
                backup_path.unlink()
        if skill_path.exists() or skill_path.is_symlink():
            skill_path.rename(backup_path)
        shutil.copytree(source_path, skill_path)
        yield
    finally:
        if skill_path.exists() or skill_path.is_symlink():
            if skill_path.is_dir() and not skill_path.is_symlink():
                shutil.rmtree(skill_path)
            else:
                skill_path.unlink()
        if backup_path.exists() or backup_path.is_symlink():
            backup_path.rename(skill_path)


def process_run(raw_path: Path, run_dir: Path, eval_case: EvalCase) -> dict:
    events = load_jsonl(raw_path)
    result = extract_result(events)
    response = result["result"]
    (run_dir / "outputs").mkdir(parents=True, exist_ok=True)
    (run_dir / "outputs" / "response.md").write_text(response.rstrip() + "\n")

    expectations = score_expectations(eval_case, response)
    passed = sum(1 for item in expectations if item["passed"])
    grading = {
        "expectations": expectations,
        "summary": {
            "passed": passed,
            "failed": len(expectations) - passed,
            "total": len(expectations),
            "pass_rate": round(passed / len(expectations), 4),
        },
    }
    write_json(run_dir / "grading.json", grading)

    timing = {
        "total_tokens": result.get("usage", {}).get("input_tokens", 0)
        + result.get("usage", {}).get("output_tokens", 0),
        "duration_ms": result.get("duration_ms", 0),
        "total_duration_seconds": round((result.get("duration_ms", 0) or 0) / 1000, 4),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    write_json(run_dir / "timing.json", timing)

    tool_evidence = extract_tool_evidence(events)
    write_json(run_dir / "tool_evidence.json", tool_evidence)

    return {
        "pass_rate": grading["summary"]["pass_rate"],
        "duration_ms": result.get("duration_ms", 0),
        "docs_hit_count": tool_evidence["docs_hit_count"],
        "skill_bundle_hit_count": tool_evidence["skill_bundle_hit_count"],
        "skill_invocation_count": tool_evidence["skill_invocation_count"],
        "skill_context_present": tool_evidence["skill_context_present"],
    }


def ensure_successful_result(raw_path: Path, return_code: int, label: str) -> None:
    if not raw_path.exists():
        raise RuntimeError(f"{label}: output file not created")
    events = load_jsonl(raw_path)
    if extract_result(events):
        return
    tail = "\n".join(raw_path.read_text(errors="replace").splitlines()[-40:])
    raise RuntimeError(f"{label}: claude exited {return_code} without usable result\n{tail}")


def main():
    if len(sys.argv) != 2:
        print("Usage: run_production_verification.py <iteration-dir>")
        sys.exit(1)

    iteration_dir = Path(sys.argv[1]).resolve()
    repo_root = Path(__file__).resolve().parents[3]
    evals = read_evals(repo_root / "skills" / "cangjie" / "evals" / "evals.json")

    temp_root = Path(tempfile.mkdtemp(prefix="cangjie-prod-verify-"))

    run_records = []
    for case in evals:
        eval_dir = iteration_dir / case.slug
        write_json(
            eval_dir / "eval_metadata.json",
            {
                "eval_id": case.eval_id,
                "eval_name": case.slug,
                "prompt": case.prompt,
                "assertions": case.expectations,
            },
        )

        with_skill_root = create_with_skill_workspace(repo_root, temp_root, case.slug)
        docs_only_root = create_docs_only_workspace(repo_root, temp_root, case.slug)

        with_run_dir = eval_dir / "with_skill" / "run-1"
        without_run_dir = eval_dir / "without_skill" / "run-1"
        (with_run_dir / "outputs").mkdir(parents=True, exist_ok=True)
        (without_run_dir / "outputs").mkdir(parents=True, exist_ok=True)

        with_cmd = [
            "claude",
            "-p",
            f"/cangjie {case.prompt}",
            "--output-format",
            "stream-json",
            "--include-partial-messages",
            "--verbose",
            "--permission-mode",
            "bypassPermissions",
        ]
        without_cmd = [
            "claude",
            "-p",
            case.prompt,
            "--disable-slash-commands",
            "--disallowed-tools",
            "Skill",
            "--output-format",
            "stream-json",
            "--include-partial-messages",
            "--verbose",
            "--permission-mode",
            "bypassPermissions",
        ]

        with_raw = with_run_dir / "outputs" / "raw.jsonl"
        without_raw = without_run_dir / "outputs" / "raw.jsonl"

        with temporarily_install_claude_skill("cangjie", repo_root / "skills" / "cangjie"):
            with_rc = run_claude(with_cmd, with_skill_root, with_raw)
        ensure_successful_result(with_raw, with_rc, f"{case.slug} with_skill")

        with hide_local_claude_skill("cangjie"):
            without_rc = run_claude(without_cmd, docs_only_root, without_raw)
        ensure_successful_result(without_raw, without_rc, f"{case.slug} without_skill")

        with_stats = process_run(with_raw, with_run_dir, case)
        without_stats = process_run(without_raw, without_run_dir, case)

        run_records.append({"eval_id": case.eval_id, "configuration": "with_skill", **with_stats})
        run_records.append({"eval_id": case.eval_id, "configuration": "without_skill", **without_stats})

    write_json(
        iteration_dir / "verification-summary.json",
        {
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "temp_root": str(temp_root),
            "runs": run_records,
        },
    )

    aggregate_cmd = [
        "python3",
        str(Path(__file__).resolve().parent / "aggregate_benchmark.py"),
        str(iteration_dir),
        "--skill-name",
        "cangjie",
        "--skill-path",
        str(repo_root / "skills" / "cangjie"),
    ]
    subprocess.run(aggregate_cmd, check=True, cwd=str(repo_root))


if __name__ == "__main__":
    main()
