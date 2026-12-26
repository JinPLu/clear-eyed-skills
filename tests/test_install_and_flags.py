#!/usr/bin/env python3
"""Unit tests for the installer's source guard and the helper script's shared project flag."""

from __future__ import annotations

from contextlib import redirect_stdout
import importlib.util
import io
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "skill-src" / "review" / "scripts" / "inspect_project.py"

spec = importlib.util.spec_from_file_location("install_skills", ROOT / "scripts" / "install_skills.py")
assert spec and spec.loader
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        capture = redirect_stdout(io.StringIO())
        capture.__enter__()
        self.addCleanup(capture.__exit__, None, None, None)
        self.tmp = Path(tmp.name).resolve()
        self.source = self.tmp / "repo" / "skills" / "demo"
        self.source.mkdir(parents=True)
        (self.source / "SKILL.md").write_text("demo", encoding="utf-8")
        old_root, installer.ROOT = installer.ROOT, self.tmp / "repo"
        self.addCleanup(setattr, installer, "ROOT", old_root)

    def test_refuses_to_replace_its_own_source(self) -> None:
        for link in (False, True):
            with self.assertRaises(SystemExit):
                installer.install_into(self.source.parent, {"demo": self.source}, link=link, dry_run=False)
            self.assertEqual((self.source / "SKILL.md").read_text(encoding="utf-8"), "demo")

    def test_switching_from_link_to_copy_keeps_the_source(self) -> None:
        dest = self.tmp / "harness"
        installer.install_into(dest, {"demo": self.source}, link=True, dry_run=False)
        self.assertTrue((dest / "demo").is_symlink())
        installer.install_into(dest, {"demo": self.source}, link=False, dry_run=False)
        self.assertFalse((dest / "demo").is_symlink())
        self.assertTrue((self.source / "SKILL.md").is_file())

    def test_every_target_is_checked_before_installing_any(self) -> None:
        dest = self.tmp / "first"
        conflict = self.tmp / "second"
        conflict.mkdir()
        (conflict / "demo").write_text("personal")
        alias = self.tmp / "repo-alias"
        alias.symlink_to(self.source.parent)
        for bad in (conflict, alias, self.source / "nested", dest / "demo" / "nested"):
            for link in (False, True):
                with self.subTest(bad=bad, link=link), self.assertRaises(SystemExit):
                    installer.install_into([dest, bad], {"demo": self.source}, link=link, dry_run=False)
                self.assertFalse(dest.exists())
        self.assertEqual((conflict / "demo").read_text(), "personal")
        self.assertEqual((self.source / "SKILL.md").read_text(), "demo")

    def test_preserves_nested_extras_and_old_skill_names(self) -> None:
        dest = self.tmp / "out"
        (self.source / "scripts").mkdir()
        (self.source / "scripts" / "demo.py").write_text("pass")
        notes = [dest / "demo" / "notes", dest / "demo" / "scripts" / "local.py",
                 dest / "clear-eyed-audit" / "SKILL.md"]
        for path in notes:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("personal")
        installer.install_into(dest, {"demo": self.source}, link=False, dry_run=False)
        self.assertEqual((dest / "demo" / "scripts" / "demo.py").read_text(), "pass")
        with self.assertRaises(SystemExit):
            installer.install_into(dest, {"demo": self.source}, link=True, dry_run=False)
        self.assertEqual([p.read_text() for p in notes], ["personal"] * len(notes))

    def test_refuses_foreign_files_and_symlinks(self) -> None:
        dest = self.tmp / "out"
        outside = self.tmp / "outside"
        outside.mkdir()
        (outside / "SKILL.md").write_text("personal")
        (self.source / "scripts").mkdir()
        (self.source / "scripts" / "demo.py").write_text("pass")
        for i, rel in enumerate(("demo", "demo/scripts", "demo/SKILL.md", "demo/scripts/demo.py")):
            root = dest / str(i)
            path = root / rel
            path.parent.mkdir(parents=True)
            path.symlink_to(outside if path.suffix == "" else outside / "SKILL.md")
            with self.subTest(rel=rel), self.assertRaises(SystemExit):
                installer.install_into(root, {"demo": self.source}, link=False, dry_run=False)
            self.assertTrue(path.is_symlink())
        self.assertFalse((outside / "demo.py").exists())
        self.assertEqual((outside / "SKILL.md").read_text(), "personal")
        personal = dest / "demo" / "SKILL.md"
        personal.parent.mkdir()
        personal.write_text("personal")
        for link in (False, True):
            with self.assertRaises(SystemExit):
                installer.install_into(dest, {"demo": self.source}, link=link, dry_run=False)
        self.assertEqual(personal.read_text(), "personal")

    def test_updates_managed_files_and_refuses_modified_ones(self) -> None:
        dest = self.tmp / "out"
        installed = dest / "demo" / "SKILL.md"
        install = {"demo": self.source}
        installer.install_into(dest, install, link=False, dry_run=False)
        (self.source / "SKILL.md").write_text("v2")
        installer.install_into(dest, install, link=False, dry_run=False)
        self.assertEqual(installed.read_text(), "v2")
        installed.write_text("local changes")
        for link in (False, True):
            with self.assertRaises(SystemExit):
                installer.install_into([self.tmp / "first", dest], install, link=link, dry_run=False)
        self.assertFalse((self.tmp / "first").exists())
        self.assertEqual(installed.read_text(), "local changes")

    @unittest.skipUnless(shutil.which("git"), "pre-manifest upgrade requires local Git history")
    def test_pre_manifest_upgrade_only_trusts_unmodified_history(self) -> None:
        dest = self.tmp / "out"
        installed = dest / "demo" / "SKILL.md"
        installed.parent.mkdir(parents=True)
        installed.write_text("demo")
        for command in (["init", "-q"], ["add", "skills"], ["commit", "-qm", "fixture"]):
            subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                            "-c", "commit.gpgSign=false", "-c", "core.hooksPath=/dev/null", *command],
                           cwd=installer.ROOT, check=True,
                           env={k: v for k, v in os.environ.items() if not k.startswith("GIT_")})
        (self.source / "SKILL.md").write_text("v2")
        installer.install_into(dest, {"demo": self.source}, link=False, dry_run=False)
        self.assertEqual(installed.read_text(), "v2")
        (installed.parent / installer.MANIFEST).unlink()
        installed.write_text("untracked")
        with self.assertRaises(SystemExit):
            installer.install_into(dest, {"demo": self.source}, link=False, dry_run=False)
        self.assertEqual(installed.read_text(), "untracked")

    def test_copy_to_link_and_dry_run(self) -> None:
        dest = self.tmp / "out"
        installer.install_into(dest, {"demo": self.source}, link=False, dry_run=True)
        self.assertFalse(dest.exists())
        installer.install_into(dest, {"demo": self.source}, link=False, dry_run=False)
        for _ in range(2):
            installer.install_into(dest, {"demo": self.source}, link=True, dry_run=False)
        self.assertTrue((dest / "demo").is_symlink())
        self.assertEqual((dest / "demo").resolve(), self.source)

    def run_cli(self, *args: str) -> None:
        subprocess.run([sys.executable, str(ROOT / "scripts/install_skills.py"), *args],
                       env={**os.environ, "HOME": str(self.tmp)}, capture_output=True, text=True, check=True)

    def test_discovery_copies_one_codex_entry_and_preserves_claude_fields(self) -> None:
        agents, codex, claude = [self.tmp / root / "skills" for root in (".agents", ".codex", ".claude")]
        for directory in (agents, codex, claude):
            directory.mkdir(parents=True)
        self.run_cli()
        name = "clear-eyed-review"
        self.assertFalse((codex / name).exists())
        copied = (agents / name / "SKILL.md").read_text()
        original = (ROOT / "skills" / name / "SKILL.md").read_text()
        self.assertEqual((claude / name / "SKILL.md").read_text(), original)
        self.assertNotIn("argument-hint:", copied)
        self.assertNotIn("disallowed-tools:", copied)
        self.assertEqual(copied.partition("\n---\n")[2], original.partition("\n---\n")[2])
        self.run_cli("--dest", str(codex), "--skill", name)
        self.assertEqual((codex / name / "SKILL.md").read_text(), copied)
        self.run_cli("--dest", str(codex), "--link", "--skill", name)
        self.assertEqual((codex / name / "SKILL.md").read_text(), original)

    def test_claude_alias_to_one_shared_skill_is_retained(self) -> None:
        agents = self.tmp / ".agents" / "skills"
        agents.mkdir(parents=True)
        alias = self.tmp / ".claude" / "skills" / "clear-eyed-review"
        alias.parent.mkdir(parents=True)
        alias.symlink_to("../../.agents/skills/clear-eyed-review")
        self.run_cli("--skill", alias.name)
        self.assertTrue(alias.is_symlink())
        self.assertIn("disallowed-tools:", (alias / "SKILL.md").read_text())
        self.run_cli("--link", "--skill", alias.name)
        self.run_cli("--skill", alias.name)
        self.assertTrue(alias.is_symlink())
        self.assertIn("disallowed-tools:", (alias / "SKILL.md").read_text())

    def test_switch_to_separate_copies_after_linking_both_hosts(self) -> None:
        agents = self.tmp / ".agents" / "skills"
        agents.mkdir(parents=True)
        claude = self.tmp / ".claude" / "skills"
        claude.mkdir(parents=True)
        name = "clear-eyed-review"
        self.run_cli("--link", "--skill", name)
        self.run_cli("--skill", name)
        self.assertNotIn("disallowed-tools:", (agents / name / "SKILL.md").read_text())
        self.assertIn("disallowed-tools:", (claude / name / "SKILL.md").read_text())

    def test_claude_sharing_the_codex_root_keeps_restrictions(self) -> None:
        agents = self.tmp / ".agents" / "skills"
        agents.mkdir(parents=True)
        claude = self.tmp / ".claude" / "skills"
        claude.parent.mkdir()
        claude.symlink_to(agents)
        self.run_cli("--skill", "clear-eyed-review")
        self.assertIn("disallowed-tools:", (claude / "clear-eyed-review" / "SKILL.md").read_text())


class HelperFlagTests(unittest.TestCase):
    def test_every_subcommand_accepts_the_same_project_flags(self) -> None:
        for sub in ("workspace", "index", "digest"):
            text = subprocess.run(
                [sys.executable, str(HELPER), sub, "--help"], capture_output=True, text=True, check=True
            ).stdout
            for flag in ("--repo", "--workspace", "--cwd"):
                self.assertIn(flag, text, f"{sub} {flag}")

    def test_generated_skills_allow_model_invocation_with_readonly_reviews(self) -> None:
        for name in (
            "clear-eyed-reading",
            "clear-eyed-deep-reading",
            "clear-eyed-review",
            "clear-eyed-deep-review",
        ):
            skill_md = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            openai_yaml = (ROOT / "skills" / name / "agents" / "openai.yaml").read_text(encoding="utf-8")
            self.assertNotIn("disable-model-invocation:", skill_md, name)
            self.assertIn("allow_implicit_invocation: true", openai_yaml, name)
            if "review" in name:
                self.assertIn("disallowed-tools: Edit Write NotebookEdit", skill_md, name)
            else:
                self.assertNotIn("disallowed-tools:", skill_md, name)


if __name__ == "__main__":
    unittest.main()
