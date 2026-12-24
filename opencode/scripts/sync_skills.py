#!/usr/bin/env python3
"""Sync validated skills from the repository to OpenCode and Antigravity.

Canonical source: opencode/skills/
- OpenCode: ~/.config/opencode/skills (all skills)
- Antigravity: ~/.agents/skills (portable subset)

Antigravity built-ins already cover grill-me; hidden OpenCode-only skills
(metadata.opencode/autoinvoke: false) are skipped automatically. Only skills
listed in the destination manifest are ever replaced or pruned, so unrelated
custom skills in the destination directory are left untouched.

Examples:
    python3 opencode/scripts/sync_skills.py --dry-run
    python3 opencode/scripts/sync_skills.py
    python3 opencode/scripts/sync_skills.py --target agy
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from validate_skills import (  # noqa: E402
    FrontmatterError,
    is_hidden_for_opencode,
    parse_frontmatter,
    validate_root,
)

MANIFEST_NAME = ".ai-agent-dotfiles-skills.json"
AGY_BUILTIN_DUPLICATES = {"grill-me"}


def default_opencode_dir() -> Path:
    config_home = os.environ.get("XDG_CONFIG_HOME")
    base = Path(config_home).expanduser() if config_home else Path.home() / ".config"
    return base / "opencode" / "skills"


def default_agy_dir() -> Path:
    return Path.home() / ".agents" / "skills"


def read_frontmatter(skill_file: Path) -> dict[str, object]:
    lines = skill_file.read_text(encoding="utf-8").splitlines()
    data, _ = parse_frontmatter(lines)
    return data


def discover_skills(source: Path) -> dict[str, Path]:
    return {
        entry.name: entry
        for entry in sorted(source.iterdir(), key=lambda path: path.name)
        if entry.is_dir() and not entry.is_symlink()
    }


def read_manifest(destination: Path) -> list[str]:
    manifest = destination / MANIFEST_NAME
    if not manifest.is_file():
        return []
    try:
        payload = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"error: cannot read manifest {manifest}: {exc}")
    managed = payload.get("managed_skills", [])
    if not isinstance(managed, list) or not all(isinstance(x, str) for x in managed):
        raise SystemExit(f"error: invalid manifest format: {manifest}")
    return managed


def write_manifest(destination: Path, managed: list[str]) -> None:
    payload = {
        "managed_by": "AI-agent-dotfiles/opencode/scripts/sync_skills.py",
        "managed_skills": sorted(set(managed)),
    }
    manifest = destination / MANIFEST_NAME
    temp = destination / f".{MANIFEST_NAME}.tmp"
    temp.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    temp.replace(manifest)


def remove_path(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def copy_skill(source_skill: Path, destination_skill: Path) -> None:
    temp = destination_skill.parent / f".{destination_skill.name}.sync-tmp"
    remove_path(temp)
    shutil.copytree(source_skill, temp)
    remove_path(destination_skill)
    temp.rename(destination_skill)


def sync_target(
    name: str,
    destination: Path,
    source: Path,
    selected: list[str],
    dry_run: bool,
) -> None:
    previous = set(read_manifest(destination)) if destination.exists() else set()
    desired = set(selected)
    stale = sorted(previous - desired)

    print(f"\n[{name}] {source} -> {destination}")
    if not destination.exists() and dry_run:
        print("  would create destination directory")
    for skill_id in sorted(desired):
        print(f"  sync   {skill_id}")
    for skill_id in stale:
        print(f"  prune  {skill_id} (previously managed)")

    if dry_run:
        print(f"  would manage {len(desired)} skill(s)")
        return

    destination.mkdir(parents=True, exist_ok=True)
    for skill_id in stale:
        remove_path(destination / skill_id)
    for skill_id in sorted(desired):
        copy_skill(source / skill_id, destination / skill_id)
    write_manifest(destination, selected)
    print(f"  synced {len(desired)} skill(s)")


def main(argv: list[str] | None = None) -> int:
    default_source = SCRIPT_DIR.parent / "skills"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        default=default_source,
        help=f"canonical skills directory (default: {default_source})",
    )
    parser.add_argument(
        "--target",
        choices=("opencode", "agy", "both"),
        default="both",
        help="destination to update (default: both)",
    )
    parser.add_argument(
        "--opencode-dir",
        type=Path,
        default=default_opencode_dir(),
        help=f"OpenCode skills directory (default: {default_opencode_dir()})",
    )
    parser.add_argument(
        "--agy-dir",
        type=Path,
        default=default_agy_dir(),
        help=f"Antigravity skills directory (default: {default_agy_dir()})",
    )
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="ID",
        help="additional skill id to exclude from Antigravity (repeatable)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="show planned changes without writing files",
    )
    parser.add_argument(
        "--skip-validate",
        action="store_true",
        help="skip validation before syncing (not recommended)",
    )
    args = parser.parse_args(argv)

    source = args.source.expanduser().resolve()
    if not args.skip_validate:
        errors, _, _ = validate_root(source)
        if errors:
            for error in errors:
                print(f"error: {error}", file=sys.stderr)
            print("error: validation failed; fix errors before syncing", file=sys.stderr)
            return 1

    skills = discover_skills(source)
    all_ids = sorted(skills)

    hidden: set[str] = set()
    for skill_id, skill_dir in skills.items():
        try:
            metadata = read_frontmatter(skill_dir / "SKILL.md")
        except (OSError, FrontmatterError) as exc:
            print(f"error: {skill_id}: {exc}", file=sys.stderr)
            return 1
        if is_hidden_for_opencode(metadata):
            hidden.add(skill_id)

    extra_excluded = set(args.exclude)
    agy_excluded = AGY_BUILTIN_DUPLICATES | hidden | extra_excluded
    agy_ids = [skill_id for skill_id in all_ids if skill_id not in agy_excluded]

    print(f"Source: {source} ({len(all_ids)} skill(s))")
    if hidden:
        print(
            "OpenCode-only hidden skills excluded from Antigravity: "
            + ", ".join(sorted(hidden))
        )
    builtin_excluded = sorted(AGY_BUILTIN_DUPLICATES & set(all_ids))
    if builtin_excluded:
        print(
            "Antigravity built-in duplicates excluded: " + ", ".join(builtin_excluded)
        )
    if extra_excluded:
        print("Extra Antigravity exclusions: " + ", ".join(sorted(extra_excluded)))

    if args.target in {"opencode", "both"}:
        sync_target(
            "opencode",
            args.opencode_dir.expanduser(),
            source,
            all_ids,
            args.dry_run,
        )
    if args.target in {"agy", "both"}:
        sync_target(
            "agy",
            args.agy_dir.expanduser(),
            source,
            agy_ids,
            args.dry_run,
        )

    if args.dry_run:
        print("\nDry run complete; no files were changed.")
    else:
        print("\nSync complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
