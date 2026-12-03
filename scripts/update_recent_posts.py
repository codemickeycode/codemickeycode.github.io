#!/usr/bin/env python3
"""Refresh the homepage's static reading list; failed feeds retain saved posts."""

import argparse
from datetime import datetime, timezone
from html import escape
from http.client import HTTPException
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
FEED_URL = "https://blog.codemickeycode.com/feed"
SNAPSHOT = ROOT / "data" / "recent-posts.json"
HOMEPAGE = ROOT / "index.html"
ATOM = "{http://www.w3.org/2005/Atom}"
START = "            <!-- recent-posts:start -->"
END = "            <!-- recent-posts:end -->"
MAX_FEED_BYTES = 2 * 1024 * 1024
MONTHS = ("January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December")


def publication_date(value):
    date = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if date.tzinfo is None:
        raise ValueError("Publication dates must include a timezone")
    return date


def latest_posts(posts):
    """Validate the entire result before allowing either saved file to change."""
    validated = []
    for post in posts:
        title, published, url = (post[key] for key in ("title", "published", "url"))
        if not all(isinstance(value, str) and value.strip() for value in (title, published, url)):
            raise ValueError("A post is missing its title, publication date, or URL")
        date = publication_date(published)
        address = urlsplit(url)
        if (address.scheme not in ("http", "https") or not address.hostname
                or address.username or address.password
                or any(character.isspace() or ord(character) < 32 for character in url)):
            raise ValueError("Article URLs must be absolute HTTP or HTTPS URLs")
        validated.append((date, {"title": title, "published": published, "url": url}))

    validated.sort(key=lambda item: item[0].astimezone(timezone.utc), reverse=True)
    result, seen = [], set()
    for _, post in validated:
        if post["url"] not in seen:
            result.append(post)
            seen.add(post["url"])
        if len(result) == 3:
            return result
    raise ValueError("Expected at least three distinct published posts")


def parse_feed(xml):
    root = ET.fromstring(xml)
    if root.tag != ATOM + "feed":
        raise ValueError("Expected a Svbtle Atom feed")
    posts = []
    for entry in root.findall(ATOM + "entry"):
        link = next((link for link in entry.findall(ATOM + "link")
                     if link.get("rel", "alternate") == "alternate"
                     and link.get("type", "text/html") == "text/html"), None)
        posts.append({
            "title": entry.findtext(ATOM + "title", ""),
            "published": entry.findtext(ATOM + "published", ""),
            "url": link.get("href", "") if link is not None else "",
        })
    return latest_posts(posts)


def fetch_posts():
    # Svbtle rejects requests with Python's default User-Agent.
    request = Request(FEED_URL, headers={
        "User-Agent": "Mozilla/5.0 (compatible; codemickeycode.com static site refresh)",
        "Accept": "application/atom+xml, application/xml;q=0.9",
    })
    with urlopen(request, timeout=20) as response:
        xml = response.read(MAX_FEED_BYTES + 1)
    if len(xml) > MAX_FEED_BYTES:
        raise ValueError("Feed exceeds the size limit")
    return parse_feed(xml)


def render_posts(posts):
    lines = []
    for post in posts:
        date = publication_date(post["published"])
        label = f"{MONTHS[date.month - 1]} {date.day}, {date.year}"
        lines.extend([
            "            <li>",
            f'              <time datetime="{escape(post["published"], quote=True)}">{label}</time>',
            f'              <a href="{escape(post["url"], quote=True)}">{escape(post["title"])}</a>',
            "            </li>",
        ])
    return "\n".join(lines)


def update_homepage(posts):
    html = HOMEPAGE.read_text(encoding="utf-8")
    if html.count(START) != 1 or html.count(END) != 1:
        raise ValueError("Homepage must contain exactly one pair of recent-posts markers")
    before, rest = html.split(START)
    _, after = rest.split(END)
    rendered = before + START + "\n" + render_posts(posts) + "\n" + END + after
    if rendered != html:
        HOMEPAGE.write_text(rendered, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true",
                        help="Render the local JSON snapshot without contacting Svbtle")
    args = parser.parse_args()
    if args.offline:
        try:
            posts = latest_posts(json.loads(SNAPSHOT.read_text(encoding="utf-8")))
            update_homepage(posts)
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"Cannot render saved posts: {error}", file=sys.stderr)
            return 1
        print("Rendered three posts from the local snapshot.")
        return 0

    try:
        posts = fetch_posts()
    except (OSError, HTTPException, ValueError, KeyError, TypeError, ET.ParseError) as error:
        print(f"Blog refresh skipped: {error}. Saved posts and HTML retained.", file=sys.stderr)
        return 0

    update_homepage(posts)
    SNAPSHOT.write_text(json.dumps(posts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Updated the snapshot and homepage with the three latest published posts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
