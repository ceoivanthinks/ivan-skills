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
OPENAI_YAML = SKILL_DIR / "agents" / "openai.yaml"
MARKETPLACE = ROOT / ".claude-plugin" / "marketplace.json"
README = ROOT / "README.md"
README_ZH = ROOT / "README.zh-CN.md"
CHINESE = re.compile(r"[\u4e00-\u9fff]")
SIMPLIFIED_CHINESE = "\u7b80\u4f53\u4e2d\u6587"
NPX_INSTALL = "npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap"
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


def parse_openai_yaml(text: str) -> dict:
    if yaml is not None:
        data = yaml.safe_load(text)
    else:
        data = _parse_nested_yaml(text)
    if not isinstance(data, dict):
        raise ValueError("openai.yaml must be a YAML mapping")
    return data


def _parse_nested_yaml(raw: str) -> dict:
    root: dict = {}
    stack: list[tuple[int, dict]] = [(-1, root)]
    for line in raw.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip(" "))
        if ":" not in line:
            raise ValueError(f"invalid openai.yaml line: {line}")
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        if not value:
            child: dict = {}
            parent[key] = child
            stack.append((indent, child))
            continue
        if (value.startswith('"') and value.endswith('"')) or (
            value.startswith("'") and value.endswith("'")
        ):
            parent[key] = value[1:-1]
        elif value in {"true", "True"}:
            parent[key] = True
        elif value in {"false", "False"}:
            parent[key] = False
        else:
            parent[key] = value
    return root


class OpenAIMetadataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.exists = OPENAI_YAML.is_file()
        cls.text = OPENAI_YAML.read_text(encoding="utf-8") if cls.exists else ""
        cls.data = parse_openai_yaml(cls.text) if cls.exists else {}

    def test_openai_yaml_exists(self):
        self.assertTrue(OPENAI_YAML.is_file(), f"missing {OPENAI_YAML}")

    def test_openai_yaml_parses_as_mapping(self):
        self.assertTrue(self.exists, f"missing {OPENAI_YAML}")
        self.assertIsInstance(self.data, dict)
        self.assertIn("interface", self.data)
        self.assertIn("policy", self.data)
        self.assertIsInstance(self.data["interface"], dict)
        self.assertIsInstance(self.data["policy"], dict)

    def test_interface_display_name(self):
        interface = self.data.get("interface") or {}
        self.assertEqual(interface.get("display_name"), "FxTwitter Wrap")

    def test_interface_short_description_length(self):
        interface = self.data.get("interface") or {}
        short_description = interface.get("short_description", "")
        self.assertIsInstance(short_description, str)
        self.assertGreaterEqual(len(short_description), 25)
        self.assertLessEqual(len(short_description), 64)
        self.assertEqual(
            short_description,
            "Read public X posts, media, articles, and profiles",
        )

    def test_interface_default_prompt_mentions_skill(self):
        interface = self.data.get("interface") or {}
        default_prompt = interface.get("default_prompt", "")
        self.assertIsInstance(default_prompt, str)
        self.assertIn("$fxtwitter-wrap", default_prompt)
        self.assertEqual(
            default_prompt,
            "Use $fxtwitter-wrap to read this public X post and extract its text and media URLs.",
        )

    def test_policy_allow_implicit_invocation_is_true(self):
        policy = self.data.get("policy") or {}
        self.assertIs(policy.get("allow_implicit_invocation"), True)

    def test_openai_yaml_quotes_strings_and_leaves_keys_unquoted(self):
        self.assertTrue(self.exists, f"missing {OPENAI_YAML}")
        for line in self.text.splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or ":" not in stripped:
                continue
            key, value = stripped.split(":", 1)
            self.assertFalse(
                key.startswith(("'", '"')),
                f"quoted key in openai.yaml: {stripped}",
            )
            value = value.strip()
            if not value or value in {"true", "false"}:
                continue
            self.assertTrue(
                (value.startswith('"') and value.endswith('"'))
                or (value.startswith("'") and value.endswith("'")),
                f"unquoted string value in openai.yaml: {stripped}",
            )


class RepositoryLayoutTests(unittest.TestCase):
    def test_old_layout_is_gone(self):
        self.assertFalse((ROOT / "skills").exists())
        self.assertFalse((ROOT / "template").exists())
        self.assertFalse((ROOT / "tests").exists())
        self.assertFalse((ROOT / "SKILL.md").exists())

    def test_required_root_files_exist(self):
        for relative in (
            "README.md",
            "README.zh-CN.md",
            "LICENSE",
            ".gitignore",
            ".claude-plugin/marketplace.json",
            "fxtwitter-wrap/agents/openai.yaml",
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
        readme = README.read_text(encoding="utf-8")
        self.assertIn(NPX_INSTALL, readme)
        self.assertIn(f"{NPX_INSTALL} -g", readme)
        self.assertIn("https://api.fxtwitter.com", readme)
        self.assertIn("MIT", readme)
        self.assertIn(f"English | [{SIMPLIFIED_CHINESE}](README.zh-CN.md)", readme)

    def test_readme_has_bilingual_intro_and_agent_install(self):
        readme = README.read_text(encoding="utf-8")
        self.assertIsNotNone(CHINESE.search(readme), "README.md is missing a Chinese introduction")
        self.assertIn("fxtwitter-wrap", readme)
        self.assertRegex(readme, r"(?i)reads public X")
        for needle in (
            "codex",
            "ChatGPT Dots",
            "Meta Muse",
            "Muse Code",
            f"{NPX_INSTALL} -a codex",
            f"{NPX_INSTALL} -a claude-code",
            f"{NPX_INSTALL} -a cursor",
            f"{NPX_INSTALL} -a openclaw",
            "agents/openai.yaml",
            "README.zh-CN.md",
        ):
            self.assertIn(needle, readme)

    def test_readme_zh_cn_exists_with_chinese_and_npx(self):
        self.assertTrue(README_ZH.is_file(), f"missing {README_ZH}")
        readme_zh = README_ZH.read_text(encoding="utf-8")
        self.assertIsNotNone(CHINESE.search(readme_zh), "README.zh-CN.md has no Chinese content")
        self.assertIn(NPX_INSTALL, readme_zh)
        self.assertIn(f"[English](README.md) | {SIMPLIFIED_CHINESE}", readme_zh)
        for needle in (
            "codex",
            "ChatGPT Dots",
            "Meta Muse",
            "Claude Code",
            "Cursor",
            "OpenClaw",
            "MIT",
            "https://api.fxtwitter.com",
        ):
            self.assertIn(needle, readme_zh)

    def test_skill_internals_are_english(self):
        english_only = [MARKETPLACE]
        for path in SKILL_DIR.rglob("*"):
            if path.is_file():
                english_only.append(path)
        for path in english_only:
            if path.suffix.lower() not in {
                ".md",
                ".py",
                ".json",
                ".txt",
                ".yaml",
                ".yml",
                "",
            }:
                continue
            text = path.read_text(encoding="utf-8")
            self.assertIsNone(
                CHINESE.search(text),
                f"Chinese text found in {path.relative_to(ROOT)}",
            )


if __name__ == "__main__":
    unittest.main()
