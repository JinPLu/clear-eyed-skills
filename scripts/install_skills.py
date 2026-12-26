#!/usr/bin/env python3
"""Install the self-contained Clear-Eyed Reading & Review skills into agent-harness skills directories."""

from __future__ import annotations

import argparse
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ".clear-eyed-files.json"
SKILL_NAMES = (
    "clear-eyed-reading",
    "clear-eyed-deep-reading",
    "clear-eyed-review",
    "clear-eyed-deep-review",
)

# Convenience discovery only. The skills do not depend on these harnesses.
# Unknown platforms: pass --dest <that-harness-skills-dir>.
DISCOVERY_DIRS = (
    Path.home() / ".agents" / "skills",
    Path.home() / ".claude" / "skills",
    Path.home() / ".codex" / "skills",
    Path.home() / ".config" / "opencode" / "skills",
    Path.home() / ".copilot" / "skills",
    Path.home() / ".cursor" / "skills",
    Path.home() / ".gemini" / "skills",
    Path.home() / ".gemini" / "config" / "skills",
    Path.home() / ".hermes" / "skills",
    Path.home() / ".kiro" / "skills",
)


def skill_sources(selected: list[str]) -> dict[str, Path]:
    names = tuple(selected) if selected else SKILL_NAMES
    sources: dict[str, Path] = {}
    for name in names:
        if name not in SKILL_NAMES:
            raise SystemExit(f"unknown skill {name!r}; choose from {', '.join(SKILL_NAMES)}")
        path = ROOT / "skills" / name
        if not (path / "SKILL.md").is_file():
            raise SystemExit(f"missing installable skill: {path}")
        sources[name] = path
    return sources


def discovered_destinations() -> list[Path]:
    dirs = {path for path in DISCOVERY_DIRS if path.is_dir()}
    # Codex scans both locations, and doesn't merge duplicate names.
    if Path.home() / ".agents" / "skills" in dirs:
        dirs.discard(Path.home() / ".codex" / "skills")
    return sorted(dirs)


def resolve_destinations(explicit: list[Path], discover: bool) -> list[Path]:
    dests = {}
    for path in explicit + (discovered_destinations() if discover else []):
        expanded = path.expanduser()
        dests.setdefault(expanded.resolve(), expanded)
    return list(dests.values())


def linked_path(path: Path) -> Path:
    """Resolve the parent but keep the last hop distinct when two hosts link to the source."""
    if path.is_symlink():
        path = path.parent / os.readlink(path)
    return path.parent.resolve() / path.name


def skill_bytes(source_file: Path, target: Path) -> bytes:
    """Only strip Claude's optional fields from Codex copies. Keep shared Claude protection."""
    data = source_file.read_bytes()
    if source_file.name != "SKILL.md":
        return data
    home = Path.home()
    claude = home / ".claude" / "skills" / target.name
    codex_roots = {(home / root / "skills").resolve() for root in (".agents", ".codex")}
    root = target.parent.resolve()
    if root not in codex_roots or linked_path(claude) == root / target.name:
        return data
    header, end, body = data.partition(b"\n---\n")
    fields = (b"argument-hint:", b"disallowed-tools:")
    return b"\n".join(line for line in header.split(b"\n") if not line.startswith(fields)) + end + body


@lru_cache(maxsize=None)
def previous_copy(source: Path, installed: bytes) -> bool:
    """Allow upgrades from pre-manifest versions only for a known, unmodified Git blob."""
    if not (ROOT / ".git").exists():
        return False
    try:
        blob = subprocess.check_output(
            ["git", "hash-object", "--stdin"], cwd=ROOT, input=installed, stderr=subprocess.DEVNULL
        ).strip()
        changes = subprocess.check_output(
            ["git", "log", "--format=", "--no-abbrev", "--raw", "--no-renames", "--",
             source.relative_to(ROOT).as_posix()], cwd=ROOT, stderr=subprocess.DEVNULL
        )
    except (OSError, subprocess.CalledProcessError):
        return False
    return any(line.split()[3] == blob for line in changes.splitlines() if line.startswith(b":"))


def source_entries(source: Path) -> list[Path]:
    if source.is_symlink() or not (source / "SKILL.md").is_file():
        raise SystemExit(f"invalid skill source: {source}")
    entries = []
    for path in source.rglob("*"):
        if path.name == ".DS_Store" or "__pycache__" in path.parts:
            continue
        if path.is_symlink() or path.name == MANIFEST or not (path.is_dir() or path.is_file()):
            raise SystemExit(f"invalid skill source: {path}")
        if not os.access(path, os.R_OK):
            raise SystemExit(f"unreadable skill source: {path}")
        entries.append(path.relative_to(source))
    return sorted(entries)


def preflight(target: Path, source: Path, entries: list[Path], link: bool) -> None:
    if target.is_symlink():
        if target.resolve() != source.resolve():
            raise SystemExit(f"refusing to replace unrelated link: {target}")
        return
    if not target.exists():
        return
    if target.samefile(source) or not target.is_dir() or not os.access(target, os.W_OK | os.X_OK):
        raise SystemExit(f"expected a writable skill directory: {target}")
    marker = target / MANIFEST
    if marker.is_symlink() or (marker.exists() and not marker.is_file()):
        raise SystemExit(f"invalid installation record: {marker}")
    prior = json.loads(marker.read_text(encoding="utf-8")) if marker.exists() else {}
    if not isinstance(prior, dict) or (marker.exists() and "SKILL.md" not in prior):
        raise SystemExit(f"invalid installation record: {marker}")

    for rel in entries:  # sorted so each directory is checked before its children
        src, dst = source / rel, target / rel
        if dst.is_symlink():
            raise SystemExit(f"unexpected symlink: {dst}")
        if not dst.exists():
            continue
        if src.is_dir():
            if not dst.is_dir() or not os.access(dst, os.W_OK | os.X_OK):
                raise SystemExit(f"expected a writable directory: {dst}")
            continue
        if not dst.is_file():
            raise SystemExit(f"expected a regular file: {dst}")
        old = dst.read_bytes()
        if old in (src.read_bytes(), skill_bytes(src, target)):
            continue
        if hashlib.sha256(old).hexdigest() != prior.get(rel.as_posix()) and (
            marker.exists() or not previous_copy(src, old)
        ):
            raise SystemExit(f"preserving local changes at {dst}; move them before upgrading")
    if link:
        extra = set(p.relative_to(target) for p in target.rglob("*")) - set(entries) - {Path(MANIFEST)}
        if extra:
            raise SystemExit(f"cannot link over additional files: {target / min(extra)}")


def install_into(dest: Path | list[Path], sources: dict[str, Path], link: bool, dry_run: bool) -> None:
    """Check every target before changing any. Older skill names are never removed."""
    roots = [dest] if isinstance(dest, Path) else dest
    selected = {p.resolve() / name for p in roots for name in sources}
    files = {name: source_entries(source) for name, source in sources.items()}
    plan = {}
    for root in roots:
        parent = next(p for p in (root, *root.parents) if p.exists() or p.is_symlink())
        if not parent.is_dir() or not os.access(parent, os.W_OK | os.X_OK):
            raise SystemExit(f"not a writable directory: {parent}")
        for name, source in sources.items():
            target = root.resolve() / name
            for other in [(ROOT / "skills").resolve(), *plan]:
                if other == target or target in other.parents or other in target.parents:
                    raise SystemExit(f"overlapping skill directories: {target} and {other}")
            # A Claude alias into the shared skills tree must keep pointing to that skill.
            if target.is_symlink():
                alias = linked_path(target)
                if alias in selected and alias.name == name:
                    if alias.is_symlink() and linked_path(alias) != source:
                        raise SystemExit(f"ambiguous skill links: {target}")
                    continue
            preflight(target, source, files[name], link)
            plan[target] = source

    for target, source in plan.items():
        print(f"{'link' if link else 'copy'} {source.relative_to(ROOT)} -> {target}")
        if dry_run or (link and target.is_symlink()):
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            staged = Path(tmp) / "new"
            if link:
                staged.symlink_to(source, target_is_directory=True)
            else:
                staged.mkdir()
                hashes = {}
                for rel in files[target.name]:
                    src, dst = source / rel, staged / rel
                    if src.is_dir():
                        dst.mkdir()
                        continue
                    data = skill_bytes(src, target)
                    dst.write_bytes(data)
                    dst.chmod(src.stat().st_mode & 0o777)
                    hashes[rel.as_posix()] = hashlib.sha256(data).hexdigest()
                (staged / MANIFEST).write_text(json.dumps(hashes, sort_keys=True) + "\n", encoding="utf-8")
            if not link and target.is_dir() and not target.is_symlink():
                # Replace only package files, never write through a hard link.
                for name in (*hashes, MANIFEST):
                    (target / name).parent.mkdir(parents=True, exist_ok=True)
                    (staged / name).replace(target / name)
            elif target.is_symlink() or target.exists():
                old = Path(tmp) / "previous"
                target.rename(old)
                try:
                    staged.rename(target)
                except OSError:
                    old.rename(target)
                    raise
            else:
                staged.rename(target)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Install Clear-Eyed Reading & Review skills into agent-harness skills "
            "directories. The skills themselves are harness-agnostic; this script "
            "copies (or symlinks with --link) skill folders."
        )
    )
    parser.add_argument(
        "--dest",
        action="append",
        type=Path,
        default=[],
        help="skills directory for any harness; repeatable. Created if missing.",
    )
    parser.add_argument(
        "--skill",
        action="append",
        default=[],
        help="install only specific skill(s); repeatable (defaults to all 4 skills)",
    )
    parser.add_argument(
        "--link",
        action="store_true",
        help="link to the original metadata, including Claude fields rejected by Codex quick_validate.py",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="also install into every existing discovered personal skills directory",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="print destination directories and exit",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print install actions without writing",
    )
    args = parser.parse_args()

    discover = args.all or not args.dest
    dests = resolve_destinations(args.dest, discover=discover)

    if args.list:
        if not dests:
            print("no destinations; pass --dest <skills-dir>")
            return 1
        for dest in dests:
            print(dest)
        return 0

    if not dests:
        print(
            "no skills directories found; copy skills/<name> into your harness "
            "skills path, or pass --dest <skills-dir>",
            file=sys.stderr,
        )
        return 1

    sources = skill_sources(args.skill)
    install_into(dests, sources, link=args.link, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, ValueError) as exc:
        sys.exit(str(exc))
