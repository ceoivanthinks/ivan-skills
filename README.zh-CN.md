[English](README.md) | 简体中文

# ivan-skills

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap
```

Ivan Zheng（[@ceoivanthinks](https://x.com/ceoivanthinks)）开源的 [Agent Skills](https://agentskills.io) 合集。

`ivan-skills` 提供可复用的智能体技能。`fxtwitter-wrap` 通过 [FxTwitter API](https://api.fxtwitter.com) 读取公开的 X/Twitter 帖子、媒体链接、X 文章和公开用户资料，无需 OAuth，也不占用 X API 配额。附带的命令行工具只依赖 Python 3 标准库。

## 支持的智能体与安装

### 一行通用安装（`npx skills`）

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap
```

该安装方式支持 78+ 个智能体，包括 Claude Code、Codex、Cursor、OpenClaw 和 Grok Build。加上 `-g` 可进行全局安装：

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -g
```

### Codex（CLI / IDE）

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -a codex
```

Codex 会把技能安装到 `.agents/skills/fxtwitter-wrap` 或 `~/.agents/skills/fxtwitter-wrap`。软件包包含 `agents/openai.yaml`。可通过 `$fxtwitter-wrap` 或 `/skills` 调用。

### ChatGPT 与 ChatGPT Dots

**ChatGPT Dots** 是带有独立云端电脑的常驻智能体。把 `https://github.com/ceoivanthinks/ivan-skills` 粘贴给你的 Dot，并让它安装 `fxtwitter-wrap`；也可以在它的云端电脑中运行：

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap
```

**ChatGPT（网页 / 桌面端）：** 将 `fxtwitter-wrap/` 文件夹打成 zip，通过 **Skills -> Create -> Upload from your computer** 上传，然后用 `@fxtwitter-wrap` 调用。

### Meta Muse 与 Muse Code

**Muse Code** 会从 `.agents/skills/fxtwitter-wrap`、`~/.agents/skills/fxtwitter-wrap` 以及 `~/.claude/skills` 读取标准 `SKILL.md`。因此可以直接运行：

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap
```

**Meta Muse：** 把 `https://github.com/ceoivanthinks/ivan-skills` 粘贴到 Muse 对话中，并让它安装 `fxtwitter-wrap`；也可以直接把 `fxtwitter-wrap/SKILL.md` 粘贴进对话。

### Claude Code

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -a claude-code
```

Claude Code 插件市场：

```bash
/plugin marketplace add ceoivanthinks/ivan-skills
/plugin install fxtwitter-wrap@ivan-skills
```

### Cursor / OpenClaw

```bash
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -a cursor
npx skills add ceoivanthinks/ivan-skills --skill fxtwitter-wrap -a openclaw
```

### 独立命令行

```bash
python3 fxtwitter-wrap/scripts/fxtwitter.py status 2134778081307173318 --json
python3 fxtwitter-wrap/scripts/fxtwitter.py user elonmusk
```

## 技能

| 技能 | 作用 |
| --- | --- |
| [`fxtwitter-wrap`](fxtwitter-wrap/) | 通过 FxTwitter API 读取公开的 X/Twitter 帖子、媒体链接、X 文章和公开用户资料，无需 OAuth |

## 仓库结构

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

仓库根目录没有 `SKILL.md`。`npx skills` 会发现顶层的 `fxtwitter-wrap/SKILL.md` 技能目录。

## 命令行速查

在仓库根目录独立运行：

```bash
python3 fxtwitter-wrap/scripts/fxtwitter.py status https://x.com/dotey/status/2134778081307173318
python3 fxtwitter-wrap/scripts/fxtwitter.py status 2134778081307173318 --json
python3 fxtwitter-wrap/scripts/fxtwitter.py status 2134778081307173318 -t en --json
python3 fxtwitter-wrap/scripts/fxtwitter.py user elonmusk
python3 fxtwitter-wrap/scripts/fxtwitter.py user @elonmusk --json
```

`status` 接受 `x.com`、`twitter.com`、`fxtwitter.com`、`vxtwitter.com` 的帖子链接，或纯数字 ID。

`user` 需要用户名，可带或不带开头的 `@`。

`-t`/`--translate` 用于请求翻译。译文会出现在 JSON 输出的 `tweet.translation` 中。纯文本输出仍显示原文。

每次请求使用 15 秒内部超时。

- 链接或 ID 格式错误时，退出码为 `2`。
- HTTP 或网络请求失败时，退出码为 `1`，错误信息写到 stderr。

智能体工作流见 [`fxtwitter-wrap/SKILL.md`](fxtwitter-wrap/SKILL.md)。JSON 字段说明和 X 文章提取见 [`fxtwitter-wrap/references/api-and-output.md`](fxtwitter-wrap/references/api-and-output.md)。

## 测试

```bash
python3 -m unittest discover -s fxtwitter-wrap/tests -v
```

## 数据来源

帖子、文章、媒体和资料数据来自公开的 FxTwitter API：[https://api.fxtwitter.com](https://api.fxtwitter.com)。

## 许可证

[MIT](LICENSE) © 2026 Ivan Zheng (@ceoivanthinks)
