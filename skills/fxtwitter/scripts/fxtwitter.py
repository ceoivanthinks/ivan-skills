#!/usr/bin/env python3
"""Zero-dependency CLI for the public FxTwitter (FxEmbed) API v2."""

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE_URL = "https://api.fxtwitter.com"
USER_AGENT = "fxtwitter-cli/1.0 (+https://github.com/FxEmbed/FxEmbed)"


def fetch_json(path: str) -> dict:
    url = f"{BASE_URL}/{path.lstrip('/')}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        sys.stderr.write(f"HTTP {e.code} for {url}: {body[:300]}\n")
        sys.exit(1)
    except Exception as e:
        sys.stderr.write(f"Request failed for {url}: {e}\n")
        sys.exit(1)


def parse_status_target(target: str) -> tuple[str, str]:
    target = target.strip()
    m = re.search(r"(?:x\.com|twitter\.com|fxtwitter\.com|vxtwitter\.com)/([^/]+)/status/(\d+)", target)
    if m:
        return m.group(1), m.group(2)
    if target.isdigit():
        return "i", target
    sys.stderr.write(f"Invalid tweet URL or ID: {target}\n")
    sys.exit(2)


def cmd_status(args: argparse.Namespace) -> None:
    user, tweet_id = parse_status_target(args.target)
    path = f"{user}/status/{tweet_id}"
    if args.translate:
        path = f"{path}/{urllib.parse.quote(args.translate)}"
    data = fetch_json(path)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    t = data.get("tweet") or {}
    author = t.get("author") or {}
    print(f"Author: {author.get('name', '')} (@{author.get('screen_name', '')})")
    print(f"URL:    {t.get('url', '')}")
    print(f"Date:   {t.get('created_at', '')}")
    print(f"Stats:  {t.get('likes', 0)} likes | {t.get('retweets', 0)} reposts | {t.get('replies', 0)} replies | {t.get('views', 0)} views")
    print()
    article = t.get("article")
    if article and article.get("title"):
        print(f"[Article] {article.get('title')}")
        if article.get("preview_text"):
            print(article.get("preview_text"))
        print()
    print(t.get("text", ""))
    media = (t.get("media") or {}).get("all") or []
    if media:
        print("\nMedia:")
        for item in media:
            print(f"- [{item.get('type', 'media')}] {item.get('url', '')}")


def cmd_user(args: argparse.Namespace) -> None:
    handle = args.handle.strip().lstrip("@")
    data = fetch_json(handle)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    u = data.get("user") or {}
    print(f"Name:      {u.get('name', '')} (@{u.get('screen_name', '')})")
    print(f"URL:       {u.get('url', '')}")
    print(f"Followers: {u.get('followers', 0)} | Following: {u.get('following', 0)} | Tweets: {u.get('tweets', 0)}")
    if u.get("location"):
        print(f"Location:  {u.get('location')}")
    if u.get("description"):
        print(f"Bio:       {u.get('description')}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="fxtwitter", description="Read public X posts and profiles via FxTwitter API v2")
    sub = parser.add_subparsers(dest="command", required=True)

    p_status = sub.add_parser("status", help="Fetch a tweet/X post by URL or numeric ID")
    p_status.add_argument("target", help="X/Twitter post URL or numeric tweet ID")
    p_status.add_argument("-t", "--translate", help="Optional target language code (e.g. zh, en)")
    p_status.add_argument("--json", action="store_true", help="Output raw JSON")
    p_status.set_defaults(func=cmd_status)

    p_user = sub.add_parser("user", help="Fetch a public X user profile by handle")
    p_user.add_argument("handle", help="X username (with or without @)")
    p_user.add_argument("--json", action="store_true", help="Output raw JSON")
    p_user.set_defaults(func=cmd_user)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
