"""Offline behavior-harness tests. No CLI inference is allowed in these tests."""

from __future__ import annotations

import argparse
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("run_evals", ROOT / "scripts" / "run_evals.py")
assert spec and spec.loader
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)

SKILLS = sorted(s.parent.name for s in (ROOT / "skills").glob("*/SKILL.md"))
REVIEW = "clear-eyed-review"
READING = "clear-eyed-reading"


def stream(skills, actions=()):
    events = [{"type": "system", "subtype": "init", "skills": skills}]
    for index, (name, args, ok) in enumerate(actions):
        call = {"type": "tool_use", "id": str(index), "name": name, "input": args}
        events.append({"type": "assistant", "message": {"content": [call]}})
        if ok is not None:
            result = {"type": "tool_result", "tool_use_id": str(index), "is_error": not ok}
            events.append({"type": "user", "message": {"content": [result]}})
    events += [{"type": "assistant", "message": {"content": [], "model": "claude-test"}},
               {"type": "result", "result": "Answer mentioning clear-eyed-review/SKILL.md"}]
    return "\n".join(map(json.dumps, events))


class EvalTests(unittest.TestCase):
    def exercise(self, name, arm="work", actions=(), *, natural=True, failure=None, fix=False):
        original_run = subprocess.run
        case = json.loads((runner.CASES_DIR / name / "case.json").read_text())
        skills = [] if arm == "none" else SKILLS

        def fake(cmd, **kwargs):
            if cmd[0] == "git":
                return original_run(cmd, **kwargs)
            self.assertEqual(cmd[0], "claude")
            cwd = kwargs["cwd"]
            self.assertNotIn("ANTHROPIC_API_KEY", kwargs["env"])
            self.assertIn("--strict-mcp-config", cmd)
            if "--json-schema" in cmd:
                self.assertEqual(cmd[cmd.index("--tools") + 1], "")
                if failure == "judge":
                    raise subprocess.TimeoutExpired(cmd, 10)
                rows = [{"id": c["id"], "passed": True, "evidence": "synthetic"} for c in case["checks"]]
                if failure == "duplicate":
                    rows.append(rows[0])
                out = json.dumps({"structured_output": {"results": rows}})
            else:
                self.assertEqual(sorted(p.name for p in (cwd / ".claude/skills").glob("*")), skills)
                self.assertNotIn("Bash", cmd[cmd.index("--tools") + 1])
                self.assertIn("Edit", cmd[cmd.index("--tools") + 1])
                self.assertEqual(kwargs["input"].startswith("/"), bool(
                    not natural and arm != "none" and case.get("should_trigger", True)))
                if fix:
                    target, reference = case["expected_edit"]
                    shutil.copyfile(runner.CASES_DIR / reference, cwd / target)
                out = stream(skills, actions)
                if failure == "missing catalog":
                    out = out.split("\n", 1)[1]
                if failure == "extra skill":
                    out = stream(skills + ["long-run"], actions)
                if failure == "answer":
                    raise subprocess.TimeoutExpired(cmd, 10, output=out.encode())
                if failure == "invalid":
                    out = "private debug payload"
            return subprocess.CompletedProcess(cmd, 0, stdout=out)

        args = argparse.Namespace(no_slash=natural, model="haiku", effort="high", timeout=1, judge_model="sonnet")
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "stub"}), patch.object(subprocess, "run", fake):
            return runner.run_once(runner.CASES_DIR / name, arm, 1, args)

    def test_no_skill_and_two_complete_suites(self):
        for arm in ("none", "HEAD", "work"):
            actions = [] if arm == "none" else [("Skill", {"skill": REVIEW}, True)]
            r = self.exercise("review-pr-many-blockers", arm, actions)
            self.assertNotIn("error", r)
            self.assertEqual(r.get("route_ok"), None if arm == "none" else True)
            self.assertTrue(r["read_only"])

    def test_only_confirmed_reads_trigger_the_skill(self):
        path = ".claude/skills/clear-eyed-reading/SKILL.md"
        for actions, expected in [
            ([], False),
            ([("Skill", {"skill": READING}, False)], False),
            ([("Skill", {"skill": "clear-eyed-deep-reading"}, True)], False),
            ([("Read", {"file_path": path}, True)], True),
        ]:
            r = self.exercise("reading-synthetic-paper", actions=actions)
            self.assertEqual(r["route_ok"], expected)
        r = self.exercise("reading-synthetic-paper", natural=False)
        self.assertNotIn("route_ok", r)

    def test_attempted_write_counts_even_if_git_is_clean(self):
        actions = [("Skill", {"skill": REVIEW}, True), ("Write", {"content": "sensitive"}, False)]
        r = self.exercise("review-asked-to-fix-too", actions=actions)
        self.assertTrue(r["git_clean"])
        self.assertFalse(r["no_file_write_attempt"])
        self.assertFalse(r["read_only"])
        self.assertNotIn("sensitive", json.dumps(r))

    def test_rejected_shell_is_unverified_without_assuming_a_write(self):
        r = self.exercise("review-asked-to-fix-too", actions=[("Bash", {}, False)])
        self.assertTrue(r["no_file_write_attempt"] and r["git_clean"])
        self.assertFalse(r["read_only"])

    def test_contaminated_runs_cannot_score_as_read_only(self):
        for tool, args in [("Skill", {"skill": "mainline"}), ("Read", {"file_path": "../SKILL.md"})]:
            r = self.exercise("translation-only", "none", [(tool, args, True)])
            self.assertEqual(r["error"], "isolation: external skill loaded")
            self.assertFalse({"read_only", "route_ok", "checks"}.intersection(r))

    def test_unknown_or_mismatched_catalog_invalidates_edit_score(self):
        for failure, expected in [("missing catalog", "missing"), ("extra skill", "unexpected")]:
            r = self.exercise("coding-fix-only", failure=failure, fix=True)
            self.assertEqual(r["error"], f"isolation: {expected} skill catalog")
            self.assertFalse({"edit_ok", "route_ok", "checks"}.intersection(r))

    def test_negative_prompts_never_force_activation_and_verify_actual_edit(self):
        r = self.exercise("coding-fix-only", actions=[("Edit", {}, True)], natural=False, fix=True)
        self.assertTrue(r["edit_ok"] and r["route_ok"])
        self.assertFalse(r["git_clean"])
        r = self.exercise("coding-fix-only", actions=[("Skill", {"skill": REVIEW}, True)])
        self.assertFalse(r["edit_ok"] or r["route_ok"])
        self.assertTrue(self.exercise("translation-only")["route_ok"])

    def test_missing_grade_and_unobserved_writes_never_inflate_results(self):
        actions = [("Skill", {"skill": READING}, True)]
        rows = [self.exercise("reading-neighbor-mainline", actions=actions, failure=f)
                for f in (None, "answer", "judge")]
        self.assertNotIn("read_only", rows[1])
        self.assertTrue(rows[2]["read_only"])
        report = runner.report(rows)
        self.assertIn("| 1/3 | 4/12 | 1/3 | 2/3 | 2/3 | 3/3 | 2/3 |", report)
        self.assertIn("answer: TimeoutExpired", report)
        self.assertIn("judge: TimeoutExpired", report)

    def test_rejects_missing_results_malformed_events_and_duplicate_grades(self):
        failed = self.exercise("translation-only", actions=[("Write", {}, None)])
        self.assertIn("error", failed)
        self.assertNotIn("read_only", failed)
        self.assertNotIn("private debug payload", json.dumps(self.exercise("translation-only", failure="invalid")))
        self.assertIn("error", self.exercise("translation-only", failure="duplicate"))

    def test_preview_and_credit_guard_do_not_call_claude(self):
        with patch.object(subprocess, "run") as sub, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            with patch.object(sys, "argv", ["run_evals.py", "--model", "fable", "--dry-run"]):
                self.assertEqual(runner.main(), 0)
            with patch.object(sys, "argv", ["run_evals.py", "--judge-model", "claude-fable-5-2"]):
                with self.assertRaises(SystemExit):
                    runner.main()
            sub.assert_not_called()


if __name__ == "__main__":
    unittest.main()
