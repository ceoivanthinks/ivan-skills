#!/usr/bin/env python3
"""Structural checks for the flat fxtwitter repository layout."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
SKILL_MD = ROOT / "SKILL.md"
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
REQUIRED_ROOT_FILES = (
    "SKILL.md",
    "scripts/fxtwitter.py",
    "README.md",
    "LICENSE",
    ".claude-plugin/marketplace.json",
)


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


class FlatLayoutTests(unittest.TestCase):
    def test_required_root_files_exist(self):
        for relative in REQUIRED_ROOT_FILES:
            path = ROOT / relative
            self.assertTrue(path.is_file(), f"missing {relative}")

    def test_skills_and_template_directories_are_absent(self):
        self.assertFalse((ROOT / "skills").exists(), "skills/ must not exist")
        self.assertFalse((ROOT / "template").exists(), "template/ must not exist")

    def test_skill_frontmatter_names_fxtwitter(self):
        frontmatter = parse_frontmatter(SKILL_MD.read_text(encoding="utf-8"))
        self.assertEqual(frontmatter.get("name"), "fxtwitter")
        self.assertTrue(frontmatter.get("description", "").strip())
        self.assertEqual(frontmatter.get("license"), "MIT")

    def test_skill_script_paths_are_relative_to_root(self):
        text = SKILL_MD.read_text(encoding="utf-8")
        self.assertIn("scripts/fxtwitter.py", text)
        self.assertNotIn("skills/fxtwitter", text)


class MarketplaceStructureTests(unittest.TestCase):
    def test_marketplace_json_is_valid(self):
        self.assertTrue(MARKETPLACE.is_file(), f"missing {MARKETPLACE}")
        payload = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
        self.assertIsInstance(payload, dict)
        self.assertEqual(payload.get("name"), "fxtwitter")
        owner = payload.get("owner") or {}
        self.assertEqual(owner.get("name"), "Ivan Zheng")
        self.assertEqual(owner.get("url"), "https://x.com/ceoivanthinks")
        self.assertNotIn("email", owner)
        plugins = payload.get("plugins")
        self.assertIsInstance(plugins, list)
        self.assertEqual(len(plugins), 1)

    def test_marketplace_plugin_points_at_repo_root(self):
        payload = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
        plugin = payload["plugins"][0]
        self.assertEqual(plugin.get("name"), "fxtwitter")
        self.assertEqual(plugin.get("source"), "./")
        self.assertEqual(plugin.get("skills"), ["./"])
        self.assertEqual(plugin.get("license"), "MIT")
        self.assertEqual(
            plugin.get("homepage"),
            "https://github.com/ceoivanthinks/fxtwitter",
        )
        self.assertEqual(
            plugin.get("repository"),
            "https://github.com/ceoivanthinks/fxtwitter",
        )
        serialized = MARKETPLACE.read_text(encoding="utf-8")
        self.assertIn("./", serialized)
        self.assertIn("ceoivanthinks/fxtwitter", serialized)

        resolved = (ROOT / plugin["skills"][0]).resolve()
        self.assertTrue(resolved.is_dir())
        self.assertTrue((resolved / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
