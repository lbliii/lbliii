"""Checks against the same artifact that Pages receives."""

import sys
import unittest
from xml.etree import ElementTree

import yaml

from build import CheckLinks, ROOT, URL, legacy_markup

PUBLIC = ROOT / "dist/lbliii"


class Profile(unittest.TestCase):
    def test_runtime(self):
        self.assertFalse(sys._is_gil_enabled())

    def test_public_archive_matches_feed(self):
        feed = ElementTree.parse(PUBLIC / "rss.xml")
        links = [item.text for item in feed.findall("channel/item/link")]
        pages = set()
        for path in (ROOT / "blog/content/posts").glob("*.md"):
            if path.stem == "_index":
                continue
            data = yaml.safe_load(path.read_text().split("---\n", 2)[1])
            if (
                data.get("draft")
                or data.get("private")
                or data.get("status", "published") not in {"published", "public"}
                or data.get("visibility", "public") != "public"
            ):
                self.assertFalse((PUBLIC / "posts" / path.stem).exists())
                continue
            pages.add(path.stem)
        self.assertTrue(pages)
        self.assertCountEqual(links, [f"{URL}/posts/{slug}/" for slug in pages])
        self.assertEqual(
            pages, {p.parent.name for p in PUBLIC.glob("posts/*/index.html")}
        )

    def test_project_path_and_archive_links(self):
        checker = CheckLinks(PUBLIC)
        for path in PUBLIC.rglob("*.html"):
            html = path.read_text()
            checker.feed(html)
            self.assertNotIn('href="/lbliii/blog/posts/', html)
            self.assertNotIn("data-chirp=", html)
            self.assertNotIn("· Draft", html)
            self.assertNotIn('content="noindex"', html)
            self.assertIn('<link rel="canonical"', html)
            self.assertEqual(html.count("<h1"), 1)
        self.assertFalse(checker.errors, checker.errors)
        for slug in ("", "resume", "contact", "projects", "about", "posts"):
            self.assertTrue((PUBLIC / slug / "index.html").exists())
        self.assertTrue((PUBLIC / "assets/orbit.png").exists())

    def test_bengal_directives_keep_both_examples(self):
        for end, close in ((":::", ":::"), (":::{/tab-item}", ":::{/tab-set}")):
            md = f":::{'{tab-set}'}\n:::{'{tab-item}'} One\nFirst\n{end}\n:::{'{tab-item}'} Two\nSecond\n{end}\n{close}"
            body = legacy_markup(md)
            self.assertNotIn(":::", body)
            self.assertIn("First", body)
            self.assertIn("Second", body)

    def test_stack_paths_and_repositories(self):
        home = (PUBLIC / "index.html").read_text()
        garden = home.split('<div class="garden">', 1)[1].split("</div>", 1)[0]
        for name in (
            "pounce",
            "furatena",
            "chirp",
            "bengal",
            "rosettes",
            "patitas",
            "plume",
            "kida",
            "milo-cli",
            "zoomies",
        ):
            self.assertIn(f'href="https://github.com/lbliii/{name}"', garden)
        projects = (PUBLIC / "projects/index.html").read_text()
        for name in ("chirp-ui", "purr"):
            link = f'href="https://github.com/lbliii/{name}"'
            self.assertNotIn(link, garden)
            self.assertNotIn(link, projects)
        for mode in ("published", "live", "generator"):
            self.assertIn(f'for="{mode}"', home)
            self.assertIn(f'class="flow {mode}"', home)
        self.assertIn('href="/lbliii/#stack"', home)
