# ivan-skills

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap
```

Open-source [Agent Skills](https://agentskills.io) by Ivan Zheng ([@ceoivanthinks](https://x.com/ceoivanthinks)).

`fxtwitter-wrap` reads public X/Twitter posts, media URLs, X Articles, and public user profiles through the [FxTwitter API](https://api.fxtwitter.com) without OAuth or X API quota. The bundled CLI uses only the Python 3 standard library.

## Install

One-line install:

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap
```

Global install:

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -g
```

Install for a specific agent:

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -a claude-code
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -a cursor
```

Claude Code plugin marketplace:

```bash
/plugin marketplace add ceoivanthinks/ivan-skills
/plugin install fxtwitter-wrap@ivan-skills
```

## Skills

| Skill | What it does |
| --- | --- |
| [`fxtwitter-wrap`](fxtwitter-wrap/) | Read public X/Twitter posts, media URLs, X Articles, and public user profiles through the FxTwitter API without OAuth |

## Repository layout

```text
ivan-skills/
├── README.md
├── LICENSE
├── .gitignore
├── .claude-plugin/
│   └── marketplace.json
└── fxtwitter-wrap/
    ├── SKILL.md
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
