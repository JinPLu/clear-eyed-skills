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

    def run_cli(self, *args: str, env_extra: dict[str, str] | None = None) -> None:
        env = {k: v for k, v in os.environ.items() if k != "XDG_CONFIG_HOME"}
        env["HOME"] = str(self.tmp)
        if env_extra:
            env.update(env_extra)
        subprocess.run([sys.executable, str(ROOT / "scripts/install_skills.py"), *args],
                       env=env, capture_output=True, text=True, check=True)

    def test_discovery_includes_opencode_via_xdg_config_home_even_before_skills_subdir_exists(self) -> None:
        xdg = self.tmp / "xdg-cfg"
        (xdg / "opencode").mkdir(parents=True)
        self.run_cli("--skill", "clear-eyed-review", env_extra={"XDG_CONFIG_HOME": str(xdg)})
        installed = xdg / "opencode" / "skills" / "clear-eyed-review" / "SKILL.md"
        self.assertTrue(installed.is_file())
        self.assertEqual(installed.read_text(encoding="utf-8"), (ROOT / "skills/clear-eyed-review/SKILL.md").read_text(encoding="utf-8"))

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

    def test_retires_pristine_manifest_legacy_skills_and_respects_skill_filter(self) -> None:
        dest = self.tmp / "out"
        reading_src = self.tmp / "repo" / "skills" / "clear-eyed-reading"
        review_src = self.tmp / "repo" / "skills" / "clear-eyed-review"
        for src in (reading_src, review_src):
            src.mkdir(parents=True)
            (src / "SKILL.md").write_text(f"new {src.name}", encoding="utf-8")

        for legacy_name, extra_py in (("clear-eyed-deep-reading", False), ("clear-eyed-deep-review", True)):
            legacy_dir = dest / legacy_name
            legacy_dir.mkdir(parents=True)
            skill_bytes = f"old {legacy_name}".encode("utf-8")
            (legacy_dir / "SKILL.md").write_bytes(skill_bytes)
            manifest = {"SKILL.md": installer.hashlib.sha256(skill_bytes).hexdigest()}
            if extra_py:
                (legacy_dir / "scripts" / "__pycache__").mkdir(parents=True)
                (legacy_dir / "scripts" / "inspect_project.py").write_bytes(b"print(1)\n")
                (legacy_dir / "scripts" / "__pycache__" / "inspect_project.cpython-312.pyc").write_bytes(b"pyc")
                (legacy_dir / ".DS_Store").write_bytes(b"junk")
                manifest["scripts/inspect_project.py"] = installer.hashlib.sha256(b"print(1)\n").hexdigest()
            (legacy_dir / installer.MANIFEST).write_text(installer.json.dumps(manifest), encoding="utf-8")

        # Dry run must not remove legacy directories.
        installer.install_into(dest, {"clear-eyed-reading": reading_src}, link=False, dry_run=True)
        self.assertTrue((dest / "clear-eyed-deep-reading").is_dir())
        self.assertTrue((dest / "clear-eyed-deep-review").is_dir())

        # Installing only reading retires only clear-eyed-deep-reading.
        installer.install_into(dest, {"clear-eyed-reading": reading_src}, link=False, dry_run=False)
        self.assertFalse((dest / "clear-eyed-deep-reading").exists())
        self.assertTrue((dest / "clear-eyed-deep-review").is_dir())

        # Installing review retires clear-eyed-deep-review even with __pycache__ and .DS_Store present.
        installer.install_into(dest, {"clear-eyed-review": review_src}, link=False, dry_run=False)
        self.assertFalse((dest / "clear-eyed-deep-review").exists())
        self.assertEqual((dest / "clear-eyed-review" / "SKILL.md").read_text(), "new clear-eyed-review")

    def test_preserves_modified_or_extra_legacy_skills_without_blocking_install(self) -> None:
        dest = self.tmp / "out"
        reading_src = self.tmp / "repo" / "skills" / "clear-eyed-reading"
        review_src = self.tmp / "repo" / "skills" / "clear-eyed-review"
        for src in (reading_src, review_src):
            src.mkdir(parents=True)
            (src / "SKILL.md").write_text(f"new {src.name}", encoding="utf-8")

        # Modified SKILL.md in legacy reading.
        mod_legacy = dest / "clear-eyed-deep-reading"
        mod_legacy.mkdir(parents=True)
        (mod_legacy / "SKILL.md").write_text("user edited", encoding="utf-8")
        (mod_legacy / installer.MANIFEST).write_text(
            installer.json.dumps({"SKILL.md": installer.hashlib.sha256(b"original").hexdigest()}),
            encoding="utf-8",
        )

        # Extra personal file in legacy review.
        extra_legacy = dest / "clear-eyed-deep-review"
        extra_legacy.mkdir(parents=True)
        (extra_legacy / "SKILL.md").write_text("original", encoding="utf-8")
        (extra_legacy / "notes.md").write_text("keep me", encoding="utf-8")
        (extra_legacy / installer.MANIFEST).write_text(
            installer.json.dumps({"SKILL.md": installer.hashlib.sha256(b"original").hexdigest()}),
            encoding="utf-8",
        )

        installer.install_into(
            dest,
            {"clear-eyed-reading": reading_src, "clear-eyed-review": review_src},
            link=False,
            dry_run=False,
        )
        self.assertEqual((dest / "clear-eyed-reading" / "SKILL.md").read_text(), "new clear-eyed-reading")
        self.assertEqual((dest / "clear-eyed-review" / "SKILL.md").read_text(), "new clear-eyed-review")
        self.assertEqual((mod_legacy / "SKILL.md").read_text(), "user edited")
        self.assertEqual((extra_legacy / "notes.md").read_text(), "keep me")

    def test_retires_legacy_repo_symlinks_and_aliases_but_keeps_unrelated_links(self) -> None:
        agents = self.tmp / ".agents" / "skills"
        claude = self.tmp / ".claude" / "skills"
        outside = self.tmp / "personal-skill"
        for d in (agents, claude, outside):
            d.mkdir(parents=True)
        (outside / "SKILL.md").write_text("personal", encoding="utf-8")

        review_src = self.tmp / "repo" / "skills" / "clear-eyed-review"
        reading_src = self.tmp / "repo" / "skills" / "clear-eyed-reading"
        for src in (reading_src, review_src):
            src.mkdir(parents=True)
            (src / "SKILL.md").write_text(f"new {src.name}", encoding="utf-8")

        # Broken legacy symlink into this repo + Claude alias pointing to it.
        (agents / "clear-eyed-deep-review").symlink_to(self.tmp / "repo" / "skills" / "clear-eyed-deep-review")
        (claude / "clear-eyed-deep-review").symlink_to("../../.agents/skills/clear-eyed-deep-review")
        # Unrelated user symlink must be kept.
        (agents / "clear-eyed-deep-reading").symlink_to(outside)

        installer.install_into(
            [agents, claude],
            {"clear-eyed-reading": reading_src, "clear-eyed-review": review_src},
            link=False,
            dry_run=False,
        )
        self.assertFalse((agents / "clear-eyed-deep-review").is_symlink())
        self.assertFalse((claude / "clear-eyed-deep-review").is_symlink())
        self.assertTrue((agents / "clear-eyed-deep-reading").is_symlink())
        self.assertEqual((agents / "clear-eyed-deep-reading").resolve(), outside)

    @unittest.skipUnless(shutil.which("git"), "pre-manifest retirement requires local Git history")
    def test_retires_pre_manifest_legacy_dir_via_git_history_only_when_unmodified(self) -> None:
        repo = installer.ROOT
        reading_src = repo / "skills" / "clear-eyed-reading"
        legacy_src = repo / "skills" / "clear-eyed-deep-reading"
        reading_src.mkdir(parents=True)
        legacy_src.mkdir(parents=True)
        (reading_src / "SKILL.md").write_text("new reading", encoding="utf-8")
        (legacy_src / "SKILL.md").write_text("old deep reading", encoding="utf-8")

        git_env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        git_base = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                    "-c", "commit.gpgSign=false", "-c", "core.hooksPath=/dev/null"]
        for cmd in (["init", "-q"], ["add", "skills"], ["commit", "-qm", "v1"]):
            subprocess.run(git_base + cmd, cwd=repo, check=True, env=git_env)
        shutil.rmtree(legacy_src)
        for cmd in (["add", "-A"], ["commit", "-qm", "consolidate"]):
            subprocess.run(git_base + cmd, cwd=repo, check=True, env=git_env)

        dest_clean = self.tmp / "clean"
        (dest_clean / "clear-eyed-deep-reading").mkdir(parents=True)
        (dest_clean / "clear-eyed-deep-reading" / "SKILL.md").write_text("old deep reading", encoding="utf-8")

        dest_dirty = self.tmp / "dirty"
        (dest_dirty / "clear-eyed-deep-reading").mkdir(parents=True)
        (dest_dirty / "clear-eyed-deep-reading" / "SKILL.md").write_text("custom edits", encoding="utf-8")

        installer.install_into([dest_clean, dest_dirty], {"clear-eyed-reading": reading_src}, link=False, dry_run=False)
        self.assertFalse((dest_clean / "clear-eyed-deep-reading").exists())
        self.assertEqual((dest_dirty / "clear-eyed-deep-reading" / "SKILL.md").read_text(), "custom edits")


class HelperFlagTests(unittest.TestCase):
    def test_every_subcommand_accepts_the_same_project_flags(self) -> None:
        for sub in ("workspace", "index", "digest"):
            text = subprocess.run(
                [sys.executable, str(HELPER), sub, "--help"], capture_output=True, text=True, check=True
            ).stdout
            for flag in ("--repo", "--workspace", "--cwd"):
                self.assertIn(flag, text, f"{sub} {flag}")

    def test_generated_skills_allow_model_invocation_with_readonly_reviews(self) -> None:
        expected = ["clear-eyed-reading", "clear-eyed-review"]
        actual = sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir())
        self.assertEqual(actual, expected)
        for name in expected:
            skill_md = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            openai_yaml = (ROOT / "skills" / name / "agents" / "openai.yaml").read_text(encoding="utf-8")
            self.assertNotIn("disable-model-invocation:", skill_md, name)
            self.assertIn("allow_implicit_invocation: true", openai_yaml, name)
            if "review" in name:
                self.assertIn("disallowed-tools: Edit Write NotebookEdit", skill_md, name)
                self.assertTrue((ROOT / "skills" / name / "references" / "deep-audit.md").is_file())
                self.assertTrue((ROOT / "skills" / name / "scripts" / "inspect_project.py").is_file())
            else:
                self.assertNotIn("disallowed-tools:", skill_md, name)
                self.assertTrue((ROOT / "skills" / name / "references" / "deep-reading.md").is_file())


if __name__ == "__main__":
    unittest.main()
