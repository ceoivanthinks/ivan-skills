#!/usr/bin/env python3
"""Structural checks for the ivan-skills marketplace and skill folders."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
SKILLS_DIR = ROOT / "skills"
KEBAB_CASE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)


def parse_frontmatter(text: str) -> dict[str, str]:
    match = FRONTMATTER.match(text)
    if not match:
        raise ValueError("missing YAML frontmatter delimited by ---")

    data: dict[str, str] = {}
    lines = match.group(1).splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if ":" not in line:
            raise ValueError(f"invalid frontmatter line: {line}")
        key, raw_value = line.split(":", 1)
        key = key.strip()
        value = raw_value.strip()
        if not key:
            raise ValueError(f"empty frontmatter key in line: {line}")
        if value in {">", ">-", "|", "|-"}:
            block: list[str] = []
            i += 1
            while i < len(lines) and (lines[i].startswith("  ") or not lines[i].strip()):
                block.append(lines[i][2:] if lines[i].startswith("  ") else "")
                i += 1
            joiner = "\n" if value.startswith("|") else " "
            data[key] = joiner.join(part.strip() for part in block if part.strip()).strip()
            continue
        if (value.startswith('"') and value.endswith('"')) or (
            value.startswith("'") and value.endswith("'")
        ):
            value = value[1:-1]
        data[key] = value
        i += 1
    return data


class MarketplaceStructureTests(unittest.TestCase):
    def test_marketplace_json_is_valid(self):
        self.assertTrue(MARKETPLACE.is_file(), f"missing {MARKETPLACE}")
        payload = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
        self.assertIsInstance(payload, dict)
        self.assertEqual(payload.get("name"), "ivan-skills")
        self.assertIsInstance(payload.get("plugins"), list)
        self.assertGreater(len(payload["plugins"]), 0)
        owner = payload.get("owner") or {}
        self.assertNotIn("email", owner)

    def test_marketplace_skill_paths_exist(self):
        payload = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
        listed: list[str] = []
        for plugin in payload["plugins"]:
            skills = plugin.get("skills") or []
            self.assertIsInstance(skills, list)
            listed.extend(skills)
        self.assertGreater(len(listed), 0)
        for skill_path in listed:
            resolved = (ROOT / skill_path).resolve()
            self.assertTrue(
                resolved.is_dir(),
                f"marketplace skill path does not exist: {skill_path}",
            )
            self.assertTrue(
                (resolved / "SKILL.md").is_file(),
                f"marketplace skill path is missing SKILL.md: {skill_path}",
            )


class SkillFrontmatterTests(unittest.TestCase):
    def test_skill_folders_have_matching_frontmatter(self):
        skill_files = sorted(SKILLS_DIR.glob("*/SKILL.md"))
        self.assertGreater(len(skill_files), 0)
        for skill_md in skill_files:
            folder = skill_md.parent.name
            self.assertRegex(folder, KEBAB_CASE, f"{folder} is not kebab-case")
            frontmatter = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
            name = frontmatter.get("name", "")
            description = frontmatter.get("description", "")
            self.assertEqual(
                name,
                folder,
                f"{skill_md} name {name!r} does not match folder {folder!r}",
            )
            self.assertTrue(
                description.strip(),
                f"{skill_md} is missing a non-empty description",
            )


if __name__ == "__main__":
    unittest.main()
