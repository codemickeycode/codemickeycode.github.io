"""Run with: python3 -m unittest discover -s tests"""

from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("recent_posts", ROOT / "scripts/update_recent_posts.py")
recent = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(recent)


class RecentPostsTests(unittest.TestCase):
    def setUp(self):
        # Fixed fixtures keep these checks independent of future blog updates.
        self.posts = [
            {"title": "Newest post", "published": "2026-12-02T06:02:02-08:00",
             "url": "http://blog.codemickeycode.com/newest"},
            {"title": "Second post", "published": "2026-12-01T22:11:17-08:00",
             "url": "http://blog.codemickeycode.com/second"},
            {"title": "Older post", "published": "2026-07-11T22:07:39-07:00",
             "url": "http://blog.codemickeycode.com/older"},
        ]

    def test_sort_uses_instants_not_local_date_or_feed_order(self):
        posts = [dict(post) for post in self.posts]
        posts[0]["published"] = "2026-12-02T01:00:00+14:00"
        posts[1]["published"] = "2026-12-01T23:00:00-08:00"
        self.assertEqual(recent.latest_posts(posts)[0]["title"], posts[1]["title"])

    def test_feed_parses_alternate_article_links_and_publication_dates(self):
        entries = []
        for post in reversed(self.posts):
            entries.append(
                f'<entry><title>{post["title"]}</title>'
                f'<published>{post["published"]}</published>'
                '<updated>2099-01-01T00:00:00Z</updated>'
                '<link rel="self" href="https://example.org/api"/>'
                f'<link rel="alternate" type="text/html" href="{post["url"]}"/></entry>'
            )
        xml = '<feed xmlns="http://www.w3.org/2005/Atom">' + "".join(entries) + '</feed>'
        self.assertEqual(recent.parse_feed(xml), self.posts)

    def test_html_escaping_and_original_date_and_url(self):
        posts = [dict(post) for post in self.posts]
        posts[0]["title"] = '<script>alert("test")</script> & coffee'
        posts[0]["url"] += '?a=1&b="quoted"'
        html = recent.render_posts(recent.latest_posts(posts))
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertIn('?a=1&amp;b=&quot;quoted&quot;', html)
        self.assertIn('datetime="2026-12-01T22:11:17-08:00">December 1, 2026', html)

    def test_invalid_or_duplicate_posts_are_rejected(self):
        for field, value in [("url", "javascript:alert(1)"), ("title", " "),
                             ("published", "2026-12-01"), ("published", "bad-date")]:
            with self.subTest(field=field, value=value):
                posts = [dict(post) for post in self.posts]
                posts[0][field] = value
                with self.assertRaises(ValueError):
                    recent.latest_posts(posts)
        with self.assertRaises(ValueError):
            recent.latest_posts([self.posts[0]] * 3)

    def test_failed_refresh_keeps_both_files_byte_for_byte(self):
        failures = [TimeoutError("timeout"), HTTPError(recent.FEED_URL, 503, "unavailable", {}, None),
                    ET.ParseError("invalid XML"), ValueError("empty feed")]
        with tempfile.TemporaryDirectory() as directory:
            homepage = Path(directory) / "index.html"
            snapshot = Path(directory) / "recent-posts.json"
            homepage.write_bytes((ROOT / "index.html").read_bytes())
            snapshot.write_bytes((ROOT / "data/recent-posts.json").read_bytes())
            before = (homepage.read_bytes(), snapshot.read_bytes())
            for failure in failures:
                with self.subTest(failure=failure), patch.object(recent, "HOMEPAGE", homepage), \
                     patch.object(recent, "SNAPSHOT", snapshot), \
                     patch.object(recent, "fetch_posts", side_effect=failure), \
                     patch("sys.argv", ["update_recent_posts.py"]), redirect_stderr(io.StringIO()):
                    self.assertEqual(recent.main(), 0)
                    self.assertEqual((homepage.read_bytes(), snapshot.read_bytes()), before)

    def test_offline_render_is_idempotent_and_does_not_fetch(self):
        with tempfile.TemporaryDirectory() as directory:
            homepage = Path(directory) / "index.html"
            original = (ROOT / "index.html").read_text()
            homepage.write_text(original)
            with patch.object(recent, "HOMEPAGE", homepage), \
                 patch.object(recent, "fetch_posts") as fetch, \
                 patch("sys.argv", ["update_recent_posts.py", "--offline"]), \
                 redirect_stdout(io.StringIO()):
                self.assertEqual(recent.main(), 0)
                self.assertEqual(homepage.read_text(), original)
                fetch.assert_not_called()

    def test_empty_or_wrong_feed_is_rejected(self):
        for xml in ['<feed xmlns="http://www.w3.org/2005/Atom"/>', '<html/>', '<feed>']:
            with self.subTest(xml=xml), self.assertRaises((ValueError, ET.ParseError)):
                recent.parse_feed(xml)


if __name__ == "__main__":
    unittest.main()
