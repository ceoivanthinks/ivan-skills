# ivan-skills

Open-source [Agent Skills](https://agentskills.io) and zero-dependency CLI wrappers by Ivan Zheng ([@ceoivanthinks](https://x.com/ceoivanthinks), [ivanthinks.vercel.app](https://ivanthinks.vercel.app)).

Each skill is a folder with a `SKILL.md` file: when to use it, which command to run, and the guardrails. The matching CLI uses only the Python 3 standard library, so an agent can run one command instead of assembling API URLs.

## Skills

| Skill | What it does |
| --- | --- |
| [`fxtwitter`](skills/fxtwitter/) | Read public X/Twitter posts, media URLs, X Articles, and public user profiles through the FxTwitter API without OAuth |

## Quick install

Clone this repository, then copy the skill folder into the directory your agent loads.

```bash
git clone https://github.com/ceoivanthinks/ivan-skills.git
cd ivan-skills
```

### Claude Code

```bash
mkdir -p ~/.claude/skills
cp -R skills/fxtwitter ~/.claude/skills/fxtwitter
```

### Cursor

From the project where you want the skill available:

```bash
mkdir -p .cursor/skills
cp -R /path/to/ivan-skills/skills/fxtwitter .cursor/skills/fxtwitter
```

### Codex

```bash
mkdir -p ~/.codex/skills
cp -R skills/fxtwitter ~/.codex/skills/fxtwitter
```

### Standalone CLI

```bash
mkdir -p ~/.local/bin
ln -sf "$(pwd)/skills/fxtwitter/scripts/fxtwitter.py" ~/.local/bin/fxtwitter
chmod +x skills/fxtwitter/scripts/fxtwitter.py
fxtwitter status https://x.com/dotey/status/2134778081307173318
```

If `~/.local/bin` is not on `PATH`, run the script directly:

```bash
python3 skills/fxtwitter/scripts/fxtwitter.py status 2134778081307173318 --json
```

See [`skills/fxtwitter/README.md`](skills/fxtwitter/README.md) for full `fxtwitter` usage.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

[MIT](LICENSE) © 2026 Ivan Zheng
