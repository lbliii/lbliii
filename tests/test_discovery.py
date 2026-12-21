"""Verify the final profile export, including topic navigation."""

import json
import re
import unittest

import yaml
from html import escape

from build import ROOT, URL, portfolio_card


class Discovery(unittest.TestCase):
    def test_articles_link_to_every_topic(self):
        site = ROOT / "dist/lbliii"
        articles = "".join(p.read_text() for p in site.glob("posts/*/index.html"))
        for topic in site.glob("tags/*/index.html"):
            self.assertIn(f'href="/lbliii/tags/{topic.parent.name}/"', articles)

    def test_topic_summaries_and_destinations(self):
        topics = yaml.safe_load((ROOT / "site/topics.yaml").read_text())
        site = ROOT / "dist/lbliii"
        for slug, (title, summary, href, label) in topics.items():
            with self.subTest(topic=slug):
                html = (site / "tags" / slug / "index.html").read_text()
                self.assertIn(f"<h1>{escape(title)}</h1>", html)
                self.assertIn(f'name="description" content="{escape(summary)}"', html)
                target = "/lbliii" + href if href.startswith("/") else href
                self.assertIn(f'href="{target}"', html)
                self.assertIn(escape(label), html)

    def test_jsonld_matches_canonical(self):
        for page in (ROOT / "dist/lbliii").rglob("index.html"):
            html = page.read_text()
            payload, = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html)
            data = json.loads(payload)
            self.assertIn(f'rel="canonical" href="{data["url"]}"', html)
            self.assertEqual(data["@type"], "WebSite" if data["url"] == URL + "/" else "WebPage")

    def test_title_cannot_close_script(self):
        html = portfolio_card("<!-- export-card --><!-- /export-card -->", "slug", "</script>")
        self.assertEqual(html.count("</script>"), 1)
