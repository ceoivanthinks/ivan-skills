#!/usr/bin/env python3
"""Anthropic skill-creator validation and repository layout checks."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover - stdlib fallback for environments without PyYAML
    yaml = None

ROOT = Path(__file__).resolve().parents[2]
SKILL_DIR = ROOT / "fxtwitter-wrap"
SKILL_MD = SKILL_DIR / "SKILL.md"
SCRIPT = SKILL_DIR / "scripts" / "fxtwitter.py"
REFERENCE = SKILL_DIR / "references" / "api-and-output.md"
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
ALLOWED_KEYS = {"name", "description", "license", "compatibility"}
KEBAB_CASE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER = re.compile(r"^---\n(.*?)\n---", re.DOTALL)
COMPATIBILITY = (
    "Requires Python 3.8+ standard library and outbound HTTPS access to "
    "api.fxtwitter.com. No third-party packages or X API keys required."
)


def parse_frontmatter(text: str) -> dict:
    if not text.startswith("---"):
        raise ValueError("No YAML frontmatter found")
    match = FRONTMATTER.match(text)
    if not match:
        raise ValueError("Invalid frontmatter format")
    raw = match.group(1)
    if yaml is not None:
        data = yaml.safe_load(raw)
    else:
        data = _parse_simple_yaml(raw)
    if not isinstance(data, dict):
        raise ValueError("Frontmatter must be a YAML dictionary")
    return data


def _parse_simple_yaml(raw: str) -> dict[str, str]:
    data: dict[str, str] = {}
    for line in raw.splitlines():
        if not line.strip():
            continue
        if ":" not in line:
            raise ValueError(f"invalid frontmatter line: {line}")
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if (value.startswith('"') and value.endswith('"')) or (
            value.startswith("'") and value.endswith("'")
        ):
            value = value[1:-1]
        data[key] = value
    return data


class SkillCreatorValidationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skill_text = SKILL_MD.read_text(encoding="utf-8")
        cls.frontmatter = parse_frontmatter(cls.skill_text)

    def test_skill_md_exists(self):
        self.assertTrue(SKILL_MD.is_file(), f"missing {SKILL_MD}")

    def test_frontmatter_parses_as_yaml_mapping(self):
        self.assertIsInstance(self.frontmatter, dict)
        self.assertTrue(self.skill_text.startswith("---"))

    def test_allowed_frontmatter_keys_only(self):
        unexpected = set(self.frontmatter) - ALLOWED_KEYS
        self.assertFalse(
            unexpected,
            f"unexpected frontmatter keys: {sorted(unexpected)}",
        )
        self.assertTrue({"name", "description"}.issubset(self.frontmatter))

    def test_name_matches_folder_and_kebab_case(self):
        name = self.frontmatter.get("name", "")
        self.assertIsInstance(name, str)
        name = name.strip()
        self.assertEqual(name, "fxtwitter-wrap")
        self.assertEqual(name, SKILL_DIR.name)
        self.assertRegex(name, r"^[a-z0-9-]+$")
        self.assertRegex(name, KEBAB_CASE)
        self.assertFalse(name.startswith("-") or name.endswith("-") or "--" in name)
        self.assertLessEqual(len(name), 64)

    def test_description_constraints(self):
        description = self.frontmatter.get("description", "")
        self.assertIsInstance(description, str)
        description = description.strip()
        self.assertTrue(description)
        self.assertLessEqual(len(description), 1024)
        self.assertNotIn("<", description)
        self.assertNotIn(">", description)
        lowered = description.lower()
        for trigger in (
            "x.com",
            "twitter.com",
            "fxtwitter.com",
            "vxtwitter.com",
            "tweet",
            "article",
            "profile",
        ):
            self.assertIn(trigger, lowered)

    def test_license_and_compatibility(self):
        self.assertEqual(self.frontmatter.get("license"), "MIT")
        compatibility = self.frontmatter.get("compatibility", "")
        self.assertIsInstance(compatibility, str)
        self.assertEqual(compatibility, COMPATIBILITY)
        self.assertLessEqual(len(compatibility), 500)

    def test_skill_md_is_concise_and_references_resources(self):
        lines = self.skill_text.splitlines()
        self.assertLess(len(lines), 150)
        self.assertTrue(REFERENCE.is_file(), f"missing {REFERENCE}")
        self.assertTrue(SCRIPT.is_file(), f"missing {SCRIPT}")
        self.assertIn("references/api-and-output.md", self.skill_text)
        self.assertIn("scripts/fxtwitter.py", self.skill_text)
        self.assertIn("python3 scripts/fxtwitter.py", self.skill_text)

    def test_reference_covers_required_details(self):
        text = REFERENCE.read_text(encoding="utf-8")
        self.assertIn("tweet.article.content.blocks", text)
        self.assertIn("tweet.translation", text)
        self.assertIn("-t", text)
        self.assertIn("--translate", text)
        self.assertIn("exit", text.lower())


class RepositoryLayoutTests(unittest.TestCase):
    def test_old_layout_is_gone(self):
        self.assertFalse((ROOT / "skills").exists())
        self.assertFalse((ROOT / "template").exists())
        self.assertFalse((ROOT / "tests").exists())
        self.assertFalse((ROOT / "SKILL.md").exists())

    def test_required_root_files_exist(self):
        for relative in (
            "README.md",
            "LICENSE",
            ".gitignore",
            ".claude-plugin/marketplace.json",
        ):
            self.assertTrue((ROOT / relative).is_file(), f"missing {relative}")

    def test_marketplace_json_resolves_skill(self):
        payload = json.loads(MARKETPLACE.read_text(encoding="utf-8"))
        self.assertEqual(payload.get("name"), "ivan-skills")
        owner = payload.get("owner") or {}
        self.assertEqual(owner.get("name"), "Ivan Zheng")
        self.assertEqual(owner.get("url"), "https://x.com/ceoivanthinks")
        plugins = payload.get("plugins")
        self.assertIsInstance(plugins, list)
        self.assertEqual(len(plugins), 1)
        plugin = plugins[0]
        self.assertEqual(plugin.get("name"), "fxtwitter-wrap")
        self.assertEqual(plugin.get("source"), "./")
        self.assertIs(plugin.get("strict"), False)
        self.assertEqual(plugin.get("skills"), ["./fxtwitter-wrap"])
        self.assertEqual(plugin.get("license"), "MIT")
        self.assertEqual(
            plugin.get("homepage"), "https://github.com/ceoivanthinks/ivan-skills"
        )
        self.assertEqual(
            plugin.get("repository"), "https://github.com/ceoivanthinks/ivan-skills"
        )
        resolved = (ROOT / plugin["skills"][0] / "SKILL.md").resolve()
        self.assertEqual(resolved, SKILL_MD.resolve())
        self.assertTrue(resolved.is_file())

    def test_readme_leads_with_npx_install(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(
            "npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap",
            readme,
        )
        self.assertIn(
            "npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -g",
            readme,
        )
        self.assertIn("https://api.fxtwitter.com", readme)
        self.assertIn("MIT", readme)

    def test_repo_text_files_are_english(self):
        chinese = re.compile(r"[\u4e00-\u9fff]")
        for path in ROOT.rglob("*"):
            if not path.is_file():
                continue
            if ".git" in path.parts:
                continue
            if path.suffix.lower() not in {".md", ".py", ".json", ".txt", ""} and path.name not in {
                "LICENSE",
                ".gitignore",
            }:
                continue
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(
                chinese.search(text),
                f"Chinese text found in {path.relative_to(ROOT)}",
            )


if __name__ == "__main__":
    unittest.main()
