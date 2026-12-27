# fxtwitter

Zero-dependency Agent Skill and Python CLI to fetch public X/Twitter posts, media URLs, X Articles, and public user profiles via FxTwitter — no API key, no OAuth, no headless browser.

The CLI uses only the Python 3 standard library and talks to the public [FxTwitter API](https://api.fxtwitter.com). An agent can run one command instead of assembling request URLs or launching a browser.

## Installation

### Claude Code

Register this repository as a plugin marketplace, then install the skill:

```bash
/plugin marketplace add ceoivanthinks/fxtwitter
/plugin install fxtwitter@fxtwitter
```

### Cursor / Codex / OpenClaw

Clone the repository into the skills directory for your agent:

```bash
git clone https://github.com/ceoivanthinks/fxtwitter.git ~/.cursor/skills/fxtwitter
```

Codex and OpenClaw use the same layout. Point the clone at the skills folder those tools load, for example `~/.codex/skills/fxtwitter`.

### Standalone CLI

```bash
git clone https://github.com/ceoivanthinks/fxtwitter.git
cd fxtwitter
python3 scripts/fxtwitter.py status https://x.com/dotey/status/2134778081307173318
python3 scripts/fxtwitter.py user dotey
```

To put `fxtwitter` on `PATH`:

```bash
mkdir -p ~/.local/bin
chmod +x scripts/fxtwitter.py
ln -sf "$(pwd)/scripts/fxtwitter.py" ~/.local/bin/fxtwitter
```

## CLI reference

```text
python3 scripts/fxtwitter.py status <url-or-id> [--json] [-t <lang>]
python3 scripts/fxtwitter.py user <handle> [--json]
```

| Command / flag | Meaning |
| --- | --- |
| `status` | Fetch a public post by `x.com`, `twitter.com`, `fxtwitter.com`, or `vxtwitter.com` URL, or by numeric ID |
| `user` | Fetch a public profile by handle, with or without a leading `@` |
| `--json` | Print the raw FxTwitter JSON response |
| `-t`, `--translate` | Request a translation for `status`. The translated text appears under `tweet.translation` in JSON output |
| Exit `0` | Success |
| Exit `1` | HTTP or network failure; the error is written to stderr |
| Exit `2` | Malformed link, ID, or usage |

A full profile URL is not a supported `user` target. Pass the handle.

Each request uses a 15-second timeout inside the CLI.

### Examples

```bash
python3 scripts/fxtwitter.py status https://x.com/dotey/status/2134778081307173318
python3 scripts/fxtwitter.py status 2134778081307173318 --json
python3 scripts/fxtwitter.py status 2134778081307173318 -t en --json
python3 scripts/fxtwitter.py user dotey
python3 scripts/fxtwitter.py user @dotey --json
```

Plain `status` output prints the author, URL, date, engagement counts, post text, and media URLs. For an X Article it also prints the title and preview. The full article body is in JSON under `tweet.article.content.blocks`.

```bash
python3 scripts/fxtwitter.py status 2136895312090599442 --json
```

## Repository layout

```text
fxtwitter/
├── SKILL.md
├── README.md
├── LICENSE
├── .gitignore
├── .claude-plugin/
│   └── marketplace.json
├── scripts/
│   └── fxtwitter.py
└── tests/
    ├── test_fxtwitter.py
    └── test_structure.py
```

`SKILL.md` is the Agent Skill entry point. Script paths in the skill are relative to the repository root.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Attribution

Post, media, article, and profile data come from the public FxTwitter API at [https://api.fxtwitter.com](https://api.fxtwitter.com). This project is an independent CLI and Agent Skill wrapper around that API.

## License

[MIT](LICENSE) © 2026 Ivan Zheng ([@ceoivanthinks](https://x.com/ceoivanthinks))
