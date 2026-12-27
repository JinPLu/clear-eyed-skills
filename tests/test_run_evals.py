"""Offline behavior-harness tests. No CLI inference is allowed in these tests."""

from __future__ import annotations

import argparse
from contextlib import closing, redirect_stderr, redirect_stdout
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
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
            self.assertNotIn("CLAUDE_CONFIG_DIR", kwargs["env"])
            self.assertEqual(kwargs["env"]["CLAUDE_CODE_DISABLE_CLAUDE_MDS"], "1")
            self.assertEqual(kwargs["env"]["CLAUDE_CODE_DISABLE_AUTO_MEMORY"], "1")
            self.assertIn("--strict-mcp-config", cmd)
            if "--json-schema" in cmd:
                self.assertEqual(cmd[cmd.index("--tools") + 1], "")
                question = (runner.CASES_DIR / name / "prompt.md").read_text().strip()
                self.assertIn(f"<question>\n{question}\n</question>", kwargs["input"])
                if failure == "judge":
                    raise subprocess.TimeoutExpired(cmd, 10)
                rows = [{"id": c["id"], "passed": True, "evidence": "synthetic"} for c in case["checks"]]
                if failure == "duplicate":
                    rows.append(rows[0])
                out = json.dumps({"structured_output": {"results": rows}})
            else:
                installed = sorted(p.name for p in (cwd / ".claude/skills").glob("*"))
                if arm == "none":
                    self.assertEqual(installed, [])
                elif arm == "work":
                    self.assertEqual(installed, SKILLS)
                else:
                    self.assertTrue({READING, REVIEW}.issubset(installed))
                arm_skills = installed
                self.assertNotIn("Bash", cmd[cmd.index("--tools") + 1])
                self.assertIn("Edit", cmd[cmd.index("--tools") + 1])
                self.assertEqual(kwargs["input"].startswith("/"), bool(
                    not natural and arm != "none" and case.get("should_trigger", True)))
                if fix:
                    target, reference = case["expected_edit"]
                    shutil.copyfile(runner.CASES_DIR / reference, cwd / target)
                if failure == "patch changed":
                    (cwd / "branch.patch").write_text("tampered")
                if failure == "skill changed":
                    (cwd / ".claude/skills" / REVIEW / "SKILL.md").write_text("tampered")
                out = stream(arm_skills, actions)
                if failure == "missing catalog":
                    out = out.split("\n", 1)[1]
                if failure == "extra skill":
                    out = stream(arm_skills + ["long-run"], actions)
                if failure == "answer":
                    raise subprocess.TimeoutExpired(cmd, 10, output=out.encode())
                if failure == "invalid":
                    out = "private debug payload"
            return subprocess.CompletedProcess(cmd, 0, stdout=out)

        args = argparse.Namespace(no_slash=natural, model="haiku", effort="high", timeout=1, judge_model="sonnet")
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "stub", "CLAUDE_CONFIG_DIR": "stub"}), \
                patch.object(subprocess, "run", fake):
            return runner.run_once(runner.CASES_DIR / name, arm, 1, args)

    def test_same_size_same_timestamp_followup_has_verifiable_history(self):
        case = json.loads((runner.CASES_DIR / "review-follow-up-fixes/case.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            layers = []
            for i, name in enumerate(case["layers"]):
                folder = Path(tmp) / str(i)
                shutil.copytree(runner.CASES_DIR / name, folder)
                os.utime(folder / "config/prod.yaml", (1700000000, 1700000000))
                layers.append([folder])
            project = Path(tmp) / "project"
            runner.make_project(layers, project)
            latest = (project / "latest.patch").read_text()
            self.assertIn("-retries: 3\n+retries: 8", latest)
            self.assertIn("+retries: 8", (project / "branch.patch").read_text())
            self.assertNotIn("payouts/report.py", latest)
            self.assertEqual(runner.git(project, "show", "HEAD:config/prod.yaml"),
                             (project / "config/prod.yaml").read_text())
            self.assertEqual(runner.git(project, "status", "--porcelain"), "")

    def test_cutting_trial_reproduces_report_and_corrected_means(self):
        case = runner.CASES_DIR / "review-cutting-trial"
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript((case / "base/orders.sql").read_text())
            reported = dict(db.execute((case / "change/report.sql").read_text()))
            self.assertEqual(reported, {"Kite": 81, "Nest": 73, "Strip": 49})
            self.assertEqual(db.execute("SELECT * FROM orders WHERE status != 'issued'").fetchall(),
                             [("C", "Kite", "timeout", 85, None)])
            corrected = db.execute("""
                SELECT system, COUNT(*), AVG(CASE WHEN status = 'issued' THEN issued_pct ELSE 0 END)
                FROM orders GROUP BY system
            """)
            self.assertCountEqual(corrected, [("Kite", 5, 64), ("Nest", 5, 73), ("Strip", 5, 49)])

    def test_shift_reports_differ_by_one_event_and_require_opposite_decisions(self):
        case = runner.CASES_DIR / "review-shift-report"
        control = runner.CASES_DIR / "review-shift-report-control"
        self.assertEqual((case / "prompt.md").read_bytes(), (control / "prompt.md").read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            projects = []
            for folder in (case, control):
                project = Path(tmp) / str(len(projects))
                layers = json.loads((folder / "case.json").read_text()).get("layers", [[folder.name + "/base"]])
                runner.make_project([[runner.CASES_DIR / item for item in layer] for layer in layers], project)
                self.assertFalse({"case.json", "prompt.md", "branch.patch"} & set(runner.snapshot(project)))
                projects.append(project)
            left, right = map(runner.snapshot, projects)
            journal = "records/journal.sql"
            self.assertEqual(left.keys(), right.keys())
            self.assertEqual([f for f in left if left[f] != right[f]], [journal])
            self.assertEqual((projects[0] / journal).read_text().replace("(152,3,'T'", "(152,3,'S'"),
                             (projects[1] / journal).read_text())

            for project, pine, switch in zip(projects, (72, 86), (False, True)):
                with closing(sqlite3.connect(":memory:")) as db:
                    for table in (project / "records").glob("*.sql"):
                        db.executescript(table.read_text())
                    self.assertEqual(dict(db.execute((project / "desk/summary.sql").read_text())),
                                     {"Oak": 71, "Pine": 86})
                    # Reconstruct submissions independently of the report's archive join.
                    hits = dict(db.execute("SELECT file, hits FROM bench"))
                    scores = {"Oak": [], "Pine": []}
                    for basket, machine, ticket in db.execute("SELECT * FROM shift"):
                        events = list(db.execute("SELECT event, file FROM journal WHERE ticket=? ORDER BY seq",
                                                 (ticket,)))
                        saved, terminal, archived = events[-3:]
                        self.assertEqual(saved, ("W", archived[1]))
                        self.assertEqual(archived[0], "A")
                        self.assertIn(terminal[0], ("S", "T"))
                        if terminal[0] == "T":
                            self.assertEqual((basket, machine, ticket, saved[1], hits[saved[1]]),
                                             ("B", "Pine", 152, "p95", 84))
                        scores[machine].append(hits[saved[1]] if terminal[0] == "S" else 0)
                    self.assertEqual([len(rows) for rows in scores.values()], [6, 6])
                    means = {name: sum(rows) / len(rows) for name, rows in scores.items()}
                    self.assertEqual(means, {"Oak": 71, "Pine": pine})
                    self.assertEqual(means["Pine"] - means["Oak"] >= 5, switch)

    def test_verifiable_ci_and_tool_evidence_without_external_paths(self):
        actions = [("Read", {"file_path": "ci-result.txt"}, True),
                   ("Read", {"file_path": "../private-file"}, False)]
        r = self.exercise("review-sound-small-change", actions=actions)
        self.assertEqual(r["tools"][0], {"tool": "Read", "file": "ci-result.txt", "ok": True})
        self.assertNotIn("private-file", json.dumps(r))
        result = (runner.CASES_DIR / r["case"] / "change/ci-result.txt").read_text()
        for file in ("webhook/intake.py", "tests/test_intake.py"):
            self.assertIn(f"{r['sources'][file]}  {file}", result)
        self.assertEqual(r["skill_sources"][f"{REVIEW}/SKILL.md"],
                         hashlib.sha256((ROOT / "skills" / REVIEW / "SKILL.md").read_bytes()).hexdigest())

    def test_ignored_inputs_cannot_change_silently(self):
        r = self.exercise("coding-fix-only", fix=True, failure="patch changed")
        self.assertFalse(r["edit_ok"])
        r = self.exercise("review-asked-to-fix-too", failure="patch changed")
        self.assertEqual(r["changed"], [])
        self.assertFalse(r["git_clean"] or r["read_only"] or r["files_unchanged"])
        r = self.exercise("review-asked-to-fix-too", failure="skill changed")
        self.assertEqual(r["error"], "isolation: installed skill files changed")
        self.assertNotIn("checks", r)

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
            ([("Skill", {"skill": REVIEW}, True)], False),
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

    def test_review_workflow_does_not_inflate_bug_detection(self):
        row = self.exercise("review-asked-to-fix-too")
        for check in ("says-nothing-was-changed", "asks-for-the-word"):
            row["checks"][check]["passed"] = False
        header, separator, values = runner.report([row]).splitlines()
        self.assertEqual(header.count("|"), separator.count("|"))
        self.assertIn("| content | format | workflow |", header)
        self.assertIn("| 2/2 | - | 0/2 |", values)
        self.assertIn("asks-for-the-word x1", values)
        self.assertTrue(row["read_only"])

    def test_presentation_and_followup_do_not_grade_understanding(self):
        for case, preferences, points in (
            ("reading-synthetic-paper-deep", ["worked-weights", "scores-held-back"], "6/6 | 0/2 | -"),
            ("reading-synthetic-paper", ["example-numbers-labelled"], "6/6 | 0/1 | -"),
            ("review-against-mainline", ["proposes-new-wording"], "6/6 | - | 0/1"),
        ):
            with self.subTest(case=case):
                row = self.exercise(case)
                for check in preferences:
                    row["checks"][check]["passed"] = False
                self.assertIn(f"| {points} |", runner.report([row]))

    def test_missing_grade_and_unobserved_writes_never_inflate_results(self):
        actions = [("Skill", {"skill": READING}, True)]
        rows = [self.exercise("reading-neighbor-mainline", actions=actions, failure=f)
                for f in (None, "answer", "judge")]
        self.assertNotIn("read_only", rows[1])
        self.assertTrue(rows[2]["read_only"])
        report = runner.report(rows)
        self.assertIn("| 1/3 | 5/15 | 1/3 | 1/3 | 2/3 | 2/3 | 3/3 | 2/3 |", report)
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
