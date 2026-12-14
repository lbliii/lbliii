"""Check what crawlers can read from the final Pages artifact without scripts."""

import hashlib
from html.parser import HTMLParser
import unittest
from xml.etree import ElementTree

from PIL import Image

from build import ROOT, URL

PUBLIC = ROOT / "dist/lbliii"


class Head(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.values = {}
        self.feed(html.split("</head>", 1)[0])

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "link" and attrs.get("rel") == "canonical":
            key, value = "canonical", attrs["href"]
        elif tag == "meta":
            key = attrs.get("property") or attrs.get("name", "")
            if key != "description" and not key.startswith(("og:", "twitter:")):
                return
            value = attrs["content"]
        else:
            return
        if key in self.values or not value.strip():
            raise ValueError(f"Duplicate or empty {key}")
        self.values[key] = value


class Sharing(unittest.TestCase):
    def test_homepage_copy(self):
        html = (PUBLIC / "index.html").read_text()
        meta = Head(html).values
        self.assertIn(
            "<title>Lawrence Lane — Documentation Engineering &amp; Open Source</title>",
            html,
        )
        self.assertEqual(
            meta["og:title"], "Lawrence Lane — Documentation Engineering & Open Source"
        )
        self.assertEqual(
            meta["description"],
            "I build the tools behind the docs. Explore my open-source Python projects, "
            "documentation platforms, and field notes on building everything from Markdown "
            "parsers to web servers.",
        )

    def test_sitemap_and_share_cards(self):
        urls = []
        cards = set()
        for page in sorted(PUBLIC.rglob("index.html")):
            slug = "/".join(page.parent.relative_to(PUBLIC).parts)
            url = f"{URL}/{slug}/" if slug else URL + "/"
            urls.append(url)
            with self.subTest(url=url):
                meta = Head(page.read_text()).values
                self.assertEqual(meta["canonical"], url)
                self.assertEqual(meta["og:url"], url)
                self.assertEqual(meta["og:site_name"], "Lawrence Lane")
                self.assertEqual(
                    meta["og:type"],
                    "article" if slug.startswith("posts/") else "website",
                )
                self.assertEqual(meta["og:description"], meta["description"])
                self.assertEqual(meta["twitter:card"], "summary_large_image")
                for field in ("title", "description", "image", "image:alt"):
                    self.assertEqual(meta["og:" + field], meta["twitter:" + field])
                self.assertIn(meta["og:title"], meta["og:image:alt"])
                self.assertEqual(meta["og:image"], url + "share.jpg")
                self.assertEqual(meta["og:image:type"], "image/jpeg")
                self.assertEqual(
                    (meta["og:image:width"], meta["og:image:height"]), ("1200", "627")
                )
                card = page.with_name("share.jpg")
                self.assertLess(card.stat().st_size, 5_000_000)
                with Image.open(card) as image:
                    self.assertEqual(image.format, "JPEG")
                    self.assertEqual(image.size, (1200, 627))
                    image.load()
                digest = hashlib.sha256(card.read_bytes()).digest()
                self.assertNotIn(digest, cards)
                cards.add(digest)
        ns = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
        tree = ElementTree.parse(PUBLIC / "sitemap.xml")
        self.assertEqual(tree.getroot().tag, ns + "urlset")
        self.assertCountEqual(
            [item.text for item in tree.findall(f"{ns}url/{ns}loc")], urls
        )
