#!/usr/bin/env python3
"""Validate SKILL.md bundles against agentskills.io / Agensi rules and optionally package a ZIP."""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

import yaml

NAME_PATTERN = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_PATTERN = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
SECRET_PATTERN = re.compile(
    r"(?:sk-[A-Za-z0-9]{20,}|sk-ant-[A-Za-z0-9\-_]{20,}|ghp_[A-Za-z0-9]{20,})"
)


def parse_frontmatter(markdown_text: str) -> tuple[dict, str]:
    """Extract YAML frontmatter and markdown body."""
    if not markdown_text.startswith("---\n"):
        raise ValueError("SKILL.md must start with YAML frontmatter ('---').")
    end_idx = markdown_text.find("\n---\n", 4)
    if end_idx == -1:
        raise ValueError("SKILL.md frontmatter closing '---' delimiter not found.")
    raw_yaml = markdown_text[4:end_idx]
    body = markdown_text[end_idx + 5 :]
    data = yaml.safe_load(raw_yaml)
    if not isinstance(data, dict):
        raise ValueError("Frontmatter must parse to a YAML mapping.")
    return data, body


def validate_skill_dir(skill_dir: Path) -> list[str]:
    """Return a list of validation errors (empty list means valid)."""
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.exists():
        return [f"Missing SKILL.md in {skill_dir}"]

    text = skill_md.read_text(encoding="utf-8")
    try:
        fm, body = parse_frontmatter(text)
    except Exception as exc:
        return [str(exc)]

    name = fm.get("name")
    if not isinstance(name, str) or not name:
        errors.append("Frontmatter 'name' must be a non-empty string.")
    else:
        if len(name) > 64:
            errors.append(f"'name' exceeds 64 characters ({len(name)}).")
        if not NAME_PATTERN.match(name):
            errors.append(f"'name' ({name!r}) must be lowercase alphanumeric + hyphens only.")
        if name != skill_dir.name:
            errors.append(f"'name' ({name!r}) should match directory name ({skill_dir.name!r}).")

    desc = fm.get("description")
    if not isinstance(desc, str) or not desc.strip():
        errors.append("Frontmatter 'description' must be a non-empty string.")
    elif len(desc) > 1024:
        errors.append(f"'description' exceeds 1024 characters ({len(desc)}).")

    compat = fm.get("compatibility")
    if compat is not None:
        if not isinstance(compat, str) or len(compat) > 500:
            errors.append("'compatibility' must be a string <= 500 characters.")

    metadata = fm.get("metadata")
    if metadata is not None:
        if not isinstance(metadata, dict):
            errors.append("'metadata' must be a key-value mapping.")
        else:
            for k, v in metadata.items():
                if not isinstance(v, str):
                    errors.append(
                        f"metadata.{k} must be a quoted string (got {type(v).__name__}: {v!r})."
                    )

    # Verify relative file references resolve inside the skill folder.
    for match in LINK_PATTERN.finditer(body):
        target = match.group(1).strip()
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        rel = target.split("#", 1)[0]
        if rel and not (skill_dir / rel).exists():
            errors.append(f"Broken relative link in SKILL.md: {target!r}")

    # Security / secret check across all text files in the skill bundle.
    for path in skill_dir.rglob("*"):
        if path.is_file() and path.suffix in {".md", ".py", ".txt", ".json", ".yaml", ".yml"}:
            content = path.read_text(encoding="utf-8", errors="ignore")
            if SECRET_PATTERN.search(content):
                errors.append(f"Potential leaked credential found in {path}")
            if "curl " in content and "| sh" in content:
                errors.append(f"Unsafe 'curl | sh' pattern detected in {path}")

    return errors


def build_zip(skill_dir: Path, out_zip: Path) -> Path:
    """Package *skill_dir* cleanly as an Agensi-ready ZIP archive."""
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(skill_dir.rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc":
                arcname = path.relative_to(skill_dir)
                zf.write(path, arcname=str(arcname))
    return out_zip


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and package MediSense SKILL.md bundle")
    parser.add_argument(
        "--skill-dir",
        type=Path,
        default=Path("skills/medisense-evidence-brief"),
        help="Path to the skill directory",
    )
    parser.add_argument(
        "--build-zip",
        type=Path,
        default=None,
        help="Optional output ZIP path (e.g. dist/medisense-evidence-brief.zip)",
    )
    args = parser.parse_args()

    errors = validate_skill_dir(args.skill_dir)
    if errors:
        print("Skill validation FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"Skill validation PASSED: {args.skill_dir}")
    if args.build_zip is not None:
        out = build_zip(args.skill_dir, args.build_zip)
        print(f"Built ZIP archive: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
