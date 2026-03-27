import json
import sys
import unittest
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from run_production_verification import evaluate_check, extract_tool_evidence  # noqa: E402


class RunProductionVerificationTests(unittest.TestCase):
    def test_extract_tool_evidence_counts_skill_bundle_reads(self):
        events = [
            {
                "type": "assistant",
                "message": {
                    "content": [
                        {
                            "type": "tool_use",
                            "name": "Read",
                            "input": {
                                "file_path": "/Users/test/.claude/skills/cangjie/references/pattern-index.md"
                            },
                        },
                        {
                            "type": "tool_use",
                            "name": "Read",
                            "input": {
                                "file_path": "/Users/test/.claude/skills/cangjie/references/patterns/cjpm-project-minimal.md"
                            },
                        },
                        {
                            "type": "tool_use",
                            "name": "Read",
                            "input": {
                                "file_path": "/repo/docs/dev-guide/source_zh_cn/package/entry.md"
                            },
                        },
                    ]
                },
            }
        ]

        evidence = extract_tool_evidence(events)

        self.assertEqual(evidence["docs_hit_count"], 3)
        self.assertEqual(evidence["skill_invocation_count"], 2)
        self.assertEqual(evidence["skill_bundle_hit_count"], 2)
        self.assertFalse(evidence["skill_context_present"])

    def test_extract_tool_evidence_tracks_session_skill_context(self):
        events = [
            {
                "type": "system",
                "subtype": "init",
                "tools": ["Read", "Skill"],
                "skills": ["cangjie"],
                "slash_commands": ["cangjie"],
            }
        ]

        evidence = extract_tool_evidence(events)

        self.assertEqual(evidence["docs_hit_count"], 0)
        self.assertEqual(evidence["skill_bundle_hit_count"], 0)
        self.assertEqual(evidence["skill_invocation_count"], 1)
        self.assertTrue(evidence["skill_context_present"])
        self.assertTrue(evidence["session_capabilities"]["has_cangjie_skill"])
        self.assertTrue(evidence["session_capabilities"]["has_cangjie_slash_command"])

    def test_eval_7_mixed_language_check_accepts_chinese_executable_label(self):
        evals_path = SCRIPT_DIR.parent / "evals" / "evals.json"
        data = json.loads(evals_path.read_text())
        eval_7 = next(item for item in data["evals"] if item["id"] == 7)
        executable_check = next(
            item for item in eval_7["checks"] if item["text"] == "输出区分库模块和可执行模块"
        )
        response = """
        Foundation 层全部 static
        Runtime 层全部 dynamic
        可执行模块:
        - cactor.examples.benchmark_demo
        """

        self.assertTrue(evaluate_check(response, executable_check))


if __name__ == "__main__":
    unittest.main()
