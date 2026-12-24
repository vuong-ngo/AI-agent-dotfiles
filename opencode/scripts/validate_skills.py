#!/usr/bin/env python3
"""Validate portable Agent Skills for OpenCode and Antigravity.

Rules follow the shared Agent Skills layout plus the tighter limits of
Antigravity: flat skill directories, SKILL.md frontmatter, body size caps,
and reference file caps. Run from any directory:

    python3 opencode/scripts/validate_skills.py
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
TOP_KEY_RE = re.compile(r"^([A-Za-z0-9_-]+):(?:\s*(.*))?$")
NESTED_KEY_RE = re.compile(r"^\s+([A-Za-z0-9_./-]+):(?:\s*(.*))?$")

ID_MAX = 64
DESCRIPTION_MAX = 1024
BODY_MAX_LINES = 499  # must stay under 500 lines
BODY_MAX_BYTES = 24_000  # Antigravity preloaded body budget
REF_MAX_LINES = 800
REF_MAX_BYTES = 46_080  # 45 KiB per read

ALLOWED_TOP_KEYS = {"name", "description", "metadata", "disable-slash-command"}
ALLOWED_METADATA_KEYS = {"opencode/autoinvoke"}


class FrontmatterError(ValueError):
    pass


def _parse_scalar(raw: str) -> object:
    value = raw.strip()
    if not value:
        return ""
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    return value


def parse_frontmatter(lines: list[str]) -> tuple[dict[str, object], int]:
    """Parse the small YAML subset used by skills. Returns (data, next_line)."""
    if not lines or lines[0].strip() != "---":
        raise FrontmatterError("missing opening '---' frontmatter delimiter")

    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        raise FrontmatterError("missing closing '---' frontmatter delimiter")

    data: dict[str, object] = {}
    index = 1
    while index < end:
        line = lines[index]
        if not line.strip() or line.lstrip().startswith("#"):
            index += 1
            continue
        if line[0].isspace():
            raise FrontmatterError(f"unexpected indentation at line {index + 1}")
        match = TOP_KEY_RE.match(line)
        if not match:
            raise FrontmatterError(f"unsupported frontmatter syntax at line {index + 1}")
        key, rest = match.group(1), match.group(2) or ""
        if key in data:
            raise FrontmatterError(f"duplicate frontmatter key: {key}")

        if rest.strip() in {">", ">-", "|", "|-"}:
            style = rest.strip()
            collected: list[str] = []
            index += 1
            while index < end:
                nested = lines[index]
                if not nested.strip():
                    collected.append("")
                    index += 1
                    continue
                if not nested[0].isspace():
                    break
                collected.append(nested.strip())
                index += 1
            if style.startswith(">"):
                text = " ".join(part for part in collected if part)
            else:
                text = "\n".join(collected).strip("\n")
            data[key] = text
            continue

        if key == "metadata":
            if rest.strip():
                raise FrontmatterError("metadata must be a nested mapping")
            nested_data: dict[str, object] = {}
            index += 1
            while index < end:
                nested = lines[index]
                if not nested.strip() or nested.lstrip().startswith("#"):
                    index += 1
                    continue
                if not nested[0].isspace():
                    break
                nested_match = NESTED_KEY_RE.match(nested)
                if not nested_match:
                    raise FrontmatterError(
                        f"unsupported metadata syntax at line {index + 1}"
                    )
                nested_key = nested_match.group(1)
                if nested_key in nested_data:
                    raise FrontmatterError(f"duplicate metadata key: {nested_key}")
                nested_data[nested_key] = _parse_scalar(nested_match.group(2) or "")
                index += 1
            data[key] = nested_data
            continue

        raw_value = rest.strip()
        if raw_value and raw_value[0] not in {"'", '"'} and ": " in raw_value:
            raise FrontmatterError(
                f"plain scalar '{key}' contains ': '; quote it or use a block scalar"
            )
        data[key] = _parse_scalar(raw_value)
        index += 1

    return data, end + 1


def is_hidden_for_opencode(frontmatter: dict[str, object]) -> bool:
    if frontmatter.get("disable-model-invocation") is True:
        return True
    metadata = frontmatter.get("metadata")
    if isinstance(metadata, dict):
        return metadata.get("opencode/autoinvoke") is False
    return False


def check_links(
    text: str,
    base_dir: Path,
    skill_dir: Path,
    source_label: str,
    errors: list[str],
) -> set[Path]:
    """Validate relative Markdown links from base_dir. Returns linked skill paths."""
    linked: set[Path] = set()
    for match in LINK_RE.finditer(text):
        raw_target = match.group(1).strip().strip("<>")
        if not raw_target or raw_target.startswith(
            ("#", "http://", "https://", "mailto:", "tel:", "skill://")
        ):
            continue
        target = raw_target.split("#", 1)[0].split("?", 1)[0]
        if not target:
            continue
        if target.startswith("/"):
            errors.append(f"{source_label}: absolute link not allowed: {raw_target}")
            continue
        resolved = (base_dir / target).resolve()
        try:
            resolved.relative_to(skill_dir.resolve())
        except ValueError:
            errors.append(f"{source_label}: link escapes skill directory: {raw_target}")
            continue
        if not resolved.exists():
            errors.append(f"{source_label}: broken link: {raw_target}")
            continue
        linked.add(resolved)
    return linked


def validate_skill(skill_dir: Path, errors: list[str], warnings: list[str]) -> int:
    skill_id = skill_dir.name
    where = f"{skill_id}"
    skill_file = skill_dir / "SKILL.md"
    if not skill_file.is_file():
        errors.append(f"{where}: missing SKILL.md")
        return 0

    text = skill_file.read_text(encoding="utf-8")
    lines = text.splitlines()
    try:
        frontmatter, body_start = parse_frontmatter(lines)
    except FrontmatterError as exc:
        errors.append(f"{where}: {exc}")
        return 0

    if not ID_RE.match(skill_id):
        errors.append(f"{where}: directory must use lowercase kebab-case")
    if len(skill_id) > ID_MAX:
        errors.append(f"{where}: directory name exceeds {ID_MAX} characters")

    name = frontmatter.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append(f"{where}: frontmatter name is required")
    elif name != skill_id:
        errors.append(f"{where}: frontmatter name '{name}' must match directory")

    description = frontmatter.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append(f"{where}: frontmatter description is required")
    elif len(description) > DESCRIPTION_MAX:
        errors.append(
            f"{where}: description is {len(description)} chars (max {DESCRIPTION_MAX})"
        )

    unknown_keys = set(frontmatter) - ALLOWED_TOP_KEYS
    if unknown_keys:
        errors.append(
            f"{where}: unsupported frontmatter keys: {', '.join(sorted(unknown_keys))}"
        )

    metadata = frontmatter.get("metadata")
    if metadata is not None:
        if not isinstance(metadata, dict):
            errors.append(f"{where}: metadata must be a mapping")
        else:
            unknown_metadata = set(metadata) - ALLOWED_METADATA_KEYS
            if unknown_metadata:
                errors.append(
                    f"{where}: unsupported metadata keys: "
                    f"{', '.join(sorted(unknown_metadata))}"
                )
            for key, value in metadata.items():
                if key == "opencode/autoinvoke" and value is not False:
                    errors.append(
                        f"{where}: metadata.opencode/autoinvoke must be false"
                    )
            if "opencode/autoinvoke" in metadata and metadata.get("opencode/autoinvoke") is False:
                warnings.append(f"{where}: hidden in OpenCode; excluded from Antigravity sync")

    disable_slash = frontmatter.get("disable-slash-command")
    if disable_slash is not None and not isinstance(disable_slash, bool):
        errors.append(f"{where}: disable-slash-command must be true or false")

    body = "\n".join(lines[body_start:])
    body_lines = len(body.splitlines())
    body_bytes = len(body.encode("utf-8"))
    if not body.strip():
        errors.append(f"{where}: body is empty")
    if body_lines > BODY_MAX_LINES:
        errors.append(
            f"{where}: body is {body_lines} lines (max {BODY_MAX_LINES})"
        )
    if body_bytes > BODY_MAX_BYTES:
        errors.append(
            f"{where}: body is {body_bytes} bytes (max {BODY_MAX_BYTES})"
        )

    allowed_entries = {"SKILL.md", "references"}
    for entry in sorted(skill_dir.iterdir(), key=lambda path: path.name):
        if entry.is_symlink():
            errors.append(f"{where}: symlinks are not allowed: {entry.name}")
        if entry.name not in allowed_entries:
            errors.append(f"{where}: unexpected entry (only SKILL.md and references/ allowed): {entry.name}")

    linked_from_skill = check_links(
        body, skill_dir, skill_dir, f"{skill_id}/SKILL.md", errors
    )

    references_dir = skill_dir / "references"
    reference_files: list[Path] = []
    if references_dir.exists():
        if not references_dir.is_dir() or references_dir.is_symlink():
            errors.append(f"{where}: references must be a regular directory")
        else:
            for entry in sorted(references_dir.iterdir(), key=lambda path: path.name):
                if entry.is_symlink():
                    errors.append(f"{where}: symlinks are not allowed: references/{entry.name}")
                    continue
                if not entry.is_file() or entry.suffix != ".md":
                    errors.append(f"{where}: references/{entry.name} must be a Markdown file")
                    continue
                reference_files.append(entry)
                ref_text = entry.read_text(encoding="utf-8")
                ref_lines = len(ref_text.splitlines())
                ref_bytes = len(ref_text.encode("utf-8"))
                if ref_lines > REF_MAX_LINES:
                    errors.append(
                        f"{where}/references/{entry.name}: {ref_lines} lines "
                        f"(max {REF_MAX_LINES})"
                    )
                if ref_bytes > REF_MAX_BYTES:
                    errors.append(
                        f"{where}/references/{entry.name}: {ref_bytes} bytes "
                        f"(max {REF_MAX_BYTES})"
                    )
                check_links(
                    ref_text,
                    entry.parent,
                    skill_dir,
                    f"{skill_id}/references/{entry.name}",
                    errors,
                )
                if entry.resolve() not in linked_from_skill:
                    errors.append(
                        f"{where}: references/{entry.name} is not linked from SKILL.md"
                    )

    print(
        f"ok  {skill_id:<26} body {body_bytes:>5} B / {body_lines:>3} lines, "
        f"refs {len(reference_files)}"
    )
    return 1


def validate_root(root: Path) -> tuple[list[str], list[str], int]:
    errors: list[str] = []
    warnings: list[str] = []
    root = root.resolve()
    if not root.is_dir():
        return [f"skills root not found: {root}"], warnings, 0

    seen_ids: dict[str, Path] = {}
    count = 0
    for entry in sorted(root.iterdir(), key=lambda path: path.name):
        if entry.is_symlink():
            errors.append(f"skills root: symlinks are not allowed: {entry.name}")
            continue
        if not entry.is_dir():
            errors.append(
                f"skills root: unexpected file (put docs outside skills/): {entry.name}"
            )
            continue
        lowered = entry.name.lower()
        if lowered in seen_ids:
            errors.append(f"duplicate skill id (case-insensitive): {entry.name}")
            continue
        seen_ids[lowered] = entry
        count += validate_skill(entry, errors, warnings)

    return errors, warnings, count


def main(argv: list[str] | None = None) -> int:
    default_root = Path(__file__).resolve().parents[1] / "skills"
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=default_root,
        help=f"skills directory to validate (default: {default_root})",
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="only print errors and the final summary",
    )
    args = parser.parse_args(argv)

    if args.quiet:
        import contextlib
        import io

        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            errors, warnings, count = validate_root(args.root)
    else:
        errors, warnings, count = validate_root(args.root)

    for warning in warnings:
        print(f"warn: {warning}", file=sys.stderr)
    if errors:
        for error in errors:
            print(f"error: {error}", file=sys.stderr)
        print(f"\nValidation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1
    print(f"Validated {count} skill(s) in {args.root.resolve()}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
