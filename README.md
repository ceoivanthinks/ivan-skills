English | [简体中文](README.zh-CN.md)

# ivan-skills

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap
```

Open-source [Agent Skills](https://agentskills.io) by Ivan Zheng ([@ceoivanthinks](https://x.com/ceoivanthinks)).

`ivan-skills` is a public collection of Agent Skills. `fxtwitter-wrap` reads public X/Twitter posts, media URLs, X Articles, and public user profiles through the [FxTwitter API](https://api.fxtwitter.com) without OAuth or X API quota. The bundled CLI uses only the Python 3 standard library.

`ivan-skills` 是一组开源 Agent Skills。`fxtwitter-wrap` 通过 FxTwitter API 读取公开的 X/Twitter 帖子、媒体链接、X 文章和公开用户资料，无需 OAuth，也不占用 X API 配额。

## Supported Agents & Install

### One-line universal install (`npx skills`)

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap
```

This installer supports 78+ agents, including Claude Code, Codex, Cursor, OpenClaw, and Grok Build. Add `-g` for a global install:

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -g
```

### Codex (CLI / IDE)

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -a codex
```

Codex installs the skill to `.agents/skills/fxtwitter-wrap` or `~/.agents/skills/fxtwitter-wrap`. The package includes `agents/openai.yaml`. Invoke it with `$fxtwitter-wrap` or `/skills`.

### ChatGPT & ChatGPT Dots

**ChatGPT Dots** is an always-on agent with its own cloud computer. Paste `https://github.com/ceoivanthinks/ivan-skills` into your Dot and ask it to install `fxtwitter-wrap`, or run this command in its cloud computer:

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap
```

**ChatGPT (Web / Desktop):** zip the `fxtwitter-wrap/` folder and upload it via **Skills -> Create -> Upload from your computer**, then invoke the skill with `@fxtwitter-wrap`.

### Meta Muse & Muse Code

**Muse Code** reads standard `SKILL.md` files from `.agents/skills/fxtwitter-wrap` and `~/.agents/skills/fxtwitter-wrap`, and also from `~/.claude/skills`. This command works directly:

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap
```

**Meta Muse:** paste `https://github.com/ceoivanthinks/ivan-skills` into your Muse chat and ask it to install `fxtwitter-wrap`, or paste `fxtwitter-wrap/SKILL.md` directly into the chat.

### Claude Code

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -a claude-code
```

Claude Code plugin marketplace:

```bash
/plugin marketplace add ceoivanthinks/ivan-skills
/plugin install fxtwitter-wrap@ivan-skills
```

### Cursor / OpenClaw

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -a cursor
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -a openclaw
```

### Standalone CLI

```bash
python3 fxtwitter-wrap/scripts/fxtwitter.py status 2134778081307173318 --json
python3 fxtwitter-wrap/scripts/fxtwitter.py user elonmusk
```

## Skills

| Skill | What it does |
| --- | --- |
| [`fxtwitter-wrap`](fxtwitter-wrap/) | Read public X/Twitter posts, media URLs, X Articles, and public user profiles through the FxTwitter API without OAuth |

## Repository layout

```text
ivan-skills/
├── README.md
├── README.zh-CN.md
├── LICENSE
├── .gitignore
├── .claude-plugin/
│   └── marketplace.json
└── fxtwitter-wrap/
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    ├── scripts/
    │   └── fxtwitter.py
    ├── references/
    │   └── api-and-output.md
    └── tests/
        ├── test_fxtwitter.py
        └── test_skill.py
```

There is no repository-root `SKILL.md`. `npx skills` discovers the top-level `fxtwitter-wrap/SKILL.md` skill directory.

## CLI quick reference

Standalone usage from the repository root:

```bash
python3 fxtwitter-wrap/scripts/fxtwitter.py status https://x.com/dotey/status/2134778081307173318
python3 fxtwitter-wrap/scripts/fxtwitter.py status 2134778081307173318 --json
python3 fxtwitter-wrap/scripts/fxtwitter.py status 2134778081307173318 -t en --json
python3 fxtwitter-wrap/scripts/fxtwitter.py user elonmusk
python3 fxtwitter-wrap/scripts/fxtwitter.py user @elonmusk --json
```

`status` accepts `x.com`, `twitter.com`, `fxtwitter.com`, and `vxtwitter.com` post links, or a bare numeric ID.

`user` wants a handle, with or without a leading `@`.

`-t`/`--translate` requests a translation. The translated text appears under `tweet.translation` in JSON output. Plain output still shows the original post text.

Each request uses a 15 second internal timeout.

- A malformed link or ID exits with code `2`.
- A failed HTTP or network request exits with code `1`, with the message on stderr.

See [`fxtwitter-wrap/SKILL.md`](fxtwitter-wrap/SKILL.md) for agent workflow and [`fxtwitter-wrap/references/api-and-output.md`](fxtwitter-wrap/references/api-and-output.md) for JSON notes and X Article extraction.

## Tests

```bash
python3 -m unittest discover -s fxtwitter-wrap/tests -v
```

## Attribution

Post, article, media, and profile data come from the public FxTwitter API at [https://api.fxtwitter.com](https://api.fxtwitter.com).

## License

[MIT](LICENSE) © 2026 Ivan Zheng (@ceoivanthinks)
