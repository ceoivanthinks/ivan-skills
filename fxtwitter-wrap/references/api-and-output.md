# FxTwitter API and CLI output

Read this file when you need JSON field notes, X Article body extraction, translation JSON, a plain-text output example, or exit-code and error handling. Day-to-day commands live in `SKILL.md`.

The CLI talks to the public FxTwitter API at `https://api.fxtwitter.com`. It uses the legacy paths `/:handle/status/:id` and `/:handle`. Each request uses a 15 second internal timeout. No OAuth token or X API key is required.

## Commands and flags

```bash
python3 scripts/fxtwitter.py status <url-or-id> [--json] [-t <lang>]
python3 scripts/fxtwitter.py user <handle> [--json]
```

| Flag | Meaning |
| --- | --- |
| `--json` | Print the raw API JSON instead of the plain-text summary |
| `-t`, `--translate` | Request a translation for `status`. The language code is appended to the API path |

`-t`/`--translate` is the real translation flag. There is no `--lang` flag.

## Status JSON

A successful `status --json` response includes:

- `code` and `message`
- `tweet.url`, `tweet.id`, `tweet.text`, `tweet.created_at`
- `tweet.likes`, `tweet.retweets`, `tweet.replies`, `tweet.views`
- `tweet.bookmarks`, `tweet.quotes` when the API returns them
- `tweet.author.name`, `tweet.author.screen_name`
- `tweet.media.all[]` with `type` and direct `url` values, often on `pbs.twimg.com` or `video.twimg.com`
- `tweet.article` when the post is an X Article
- `tweet.translation` when `-t`/`--translate` was used and the API returned a translation

## User JSON

A successful `user --json` response includes:

- `code` and `message`
- `user.name`, `user.screen_name`, `user.url`
- `user.followers`, `user.following`, `user.tweets`
- `user.location` and `user.description` when present

## X Articles

Plain `status` output prints the article title and preview text, then the post text. It does not print the full article body.

The full body is in JSON under `tweet.article.content.blocks`. Each block has a `type` (for example `header-two` or `unstyled`) and a `text`.

```bash
python3 scripts/fxtwitter.py status <url-or-id> --json | python3 -c '
import json, sys
article = json.load(sys.stdin)["tweet"].get("article")
if article:
    print(article["title"])
    for block in article["content"]["blocks"]:
        print(block["text"])
'
```

## Translation

With `-t <lang> --json`, translated text appears under `tweet.translation`. Typical fields include `provider`, `source_lang`, `source_lang_en`, `target_lang`, and `text`.

Plain output still shows the original post text. Use `--json` when you need the translation.

```bash
python3 scripts/fxtwitter.py status 2134778081307173318 -t en --json
```

## Plain-text output example

```text
Author: Example Author (@example)
URL:    https://x.com/example/status/1234567890123456789
Date:   Sun Dec 20 22:28:51 +0000 2026
Stats:  12 likes | 3 reposts | 4 replies | 90 views

Public post body

Media:
- [photo] https://pbs.twimg.com/media/example.jpg?name=orig
```

If the post is an X Article, the plain output also includes:

```text
[Article] Example article title
Preview text only.
```

## Exit codes and errors

| Code | Meaning |
| --- | --- |
| `0` | Success, including `--help` |
| `1` | HTTP or network failure. The message is written to stderr |
| `2` | Malformed tweet URL or ID. The message is written to stderr |

Examples of exit `2`: a profile URL passed to `status`, or any non-numeric target that is not a supported post link.

Examples of exit `1`: HTTP 404 for a missing post or profile, HTTP 5xx, DNS failure, or the 15 second timeout.

`user` wants a handle. Passing a full profile URL is not a supported target and will fail at the API or as an invalid lookup, depending on the input.
