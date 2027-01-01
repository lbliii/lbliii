"""Check the published reader paths and the real inputs behind the cover."""

import json
import re
import unittest
from contextlib import redirect_stdout
from html import unescape
from io import StringIO

from milo import CLI

from build import ROOT, static_html
from cover_examples import greet, milo, renamed

SITE = ROOT / "dist/lbliii"


class Edition(unittest.TestCase):
    def test_featured_notes_use_only_visible_posts(self):
        import yaml

        stories = yaml.safe_load((ROOT / "site/featured.yaml").read_text())
        expected = [s["slug"] for s in stories if (SITE / s["slug"] / "index.html").exists()]
        home = (SITE / "index.html").read_text()
        links = re.findall(r'<a class="note" href="/lbliii/([^"]+)/">', home)
        self.assertTrue(links)
        self.assertEqual(links, expected)

    def test_samples_survive_the_outer_template(self):
        home = (SITE / "index.html").read_text()
        self.assertIn('data-sample="Milo">', home)
        self.assertIn('data-sample="Kida" hidden', home)
        self.assertIn('data-sample="Patitas" hidden', home)
        self.assertIn("{{ page.title }}", unescape(home))
        self.assertIn("Heading → FencedCode", home)
        self.assertIn("app greet --<mark>recipient</mark> Ada", home)

    def test_milo_calls_and_docs_agree_with_schema(self):
        for handler in (greet, renamed):
            example, name = milo(handler)
            self.assertEqual(list(json.loads(example["MCP properties"])), [name])
            self.assertIn(f"--{name}", example["llms.txt"])
            app = CLI(name="app", version="1.0", description="Say hello")
            app.command("greet", description="Return a greeting")(handler)
            output = StringIO()
            with redirect_stdout(output):
                app.run(example["Terminal"].split()[1:])
            self.assertEqual(output.getvalue().strip(), "Hello, Ada!")

    def test_reading_links_use_rendered_ids_and_escape_labels(self):
        html = static_html(
            '<h2 id="custom-id">A &amp; <code>&lt;b&gt;</code></h2>'
            '<h2 id="custom-id-2">A</h2><!-- contents -->'
        )
        for name in ("custom-id", "custom-id-2"):
            self.assertEqual(html.count(f'href="#{name}"'), 2)
        self.assertIn("A &amp; &lt;b&gt;</a>", html)
        self.assertNotIn('<aside', static_html('<h2 id="one">One</h2><!-- contents -->'))

    def test_archive_and_blueprint_connect_to_published_articles(self):
        archive = (SITE / "posts/index.html").read_text()
        articles = list(SITE.glob("posts/*/index.html"))
        self.assertEqual(archive.count("data-find="), len(articles))
        for article in articles:
            self.assertIn(f'href="/lbliii/posts/{article.parent.name}/"', archive)
        home = (SITE / "index.html").read_text()
        route, fragment = re.search(r'id="jump" href="/lbliii/([^#]+)#([^"]+)"', home).groups()
        note = (SITE / route / "index.html").read_text()
        self.assertIn(f'id="{fragment}"', note)
        self.assertIn(f'href="#{fragment}"', note)
