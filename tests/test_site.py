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
            if path == PUBLIC / "404.html":
                self.assertIn('content="noindex"', html)
                self.assertIn('href="/lbliii/posts/"', html)
                self.assertIn('href="/lbliii/"', html)
                self.assertIn('id="recovery-title"', html)
                self.assertNotIn('rel="canonical"', html)
                continue
            self.assertNotIn('content="noindex"', html)
            self.assertIn('<link rel="canonical"', html)
            self.assertEqual(html.count("<h1"), 1)
        self.assertFalse(checker.errors, checker.errors)
        for slug in ("", "resume", "contact", "projects", "about", "posts"):
            self.assertTrue((PUBLIC / slug / "index.html").exists())
        self.assertTrue((PUBLIC / "assets/orbit.png").exists())

    def test_recovery_and_current_navigation(self):
        self.assertTrue((PUBLIC / "404.html").is_file())
        for route in ("posts", "projects", "resume", "stack"):
            html = (PUBLIC / route / "index.html").read_text()
            self.assertIn(f'href="/lbliii/{route}/" aria-current="page"', html)
        note = next(PUBLIC.glob("posts/*/index.html"))
        self.assertIn('href="/lbliii/posts/" aria-current="location"', note.read_text())

    def test_kekkei_feature(self):
        projects = (PUBLIC / "projects/index.html").read_text()
        profile = (ROOT / "README.md").read_text()
        repo = "https://github.com/lbliii/kekkei"
        article = "/posts/why-did-a-capital-n-change-16-pages/"
        self.assertIn(f'href="{repo}"', projects)
        self.assertIn(f'href="{repo}#try-it-offline"', projects)
        self.assertIn(f'href="/lbliii{article}"', projects)
        self.assertIn('href="/lbliii/posts/where-did-this-example-come-from/"', projects)
        self.assertIn(f"[Kekkei]({repo})", profile)
        self.assertIn(f"({repo}#try-it-offline)", profile)
        self.assertIn(f"({URL}{article})", profile)

    def test_orrery_feature(self):
        home = (PUBLIC / "index.html").read_text()
        featured = home.split('id="featured"', 1)[1].split("</section>", 1)[0]
        projects = (PUBLIC / "projects/index.html").read_text()
        for page in (featured, projects):
            self.assertIn('href="https://orrery.lol/"', page)
            self.assertIn('href="https://github.com/lbliii/orrery"', page)
            self.assertIn('href="https://orrery.lol/how-it-works"', page)
        self.assertIn('<a class="planet" href="https://orrery.lol/">', projects)
        self.assertIn('<svg class="machine"', projects)

    def test_bengal_directives_keep_both_examples(self):
        for end, close in ((":::", ":::"), (":::{/tab-item}", ":::{/tab-set}")):
            md = f":::{'{tab-set}'}\n:::{'{tab-item}'} One\nFirst\n{end}\n:::{'{tab-item}'} Two\nSecond\n{end}\n{close}"
            body = legacy_markup(md)
            self.assertNotIn(":::", body)
            self.assertIn("First", body)
            self.assertIn("Second", body)

    def test_stack_paths_and_repositories(self):
        home = (PUBLIC / "index.html").read_text()
        projects = (PUBLIC / "projects/index.html").read_text()
        garden = projects.split('<div class="garden">', 1)[1].split("</div>", 1)[0]
        for name in (
            "pounce",
            "furatena",
            "chirp",
            "chirp/tree/main/desktop",
            "bengal",
            "rosettes",
            "patitas",
            "plume",
            "kida",
            "milo-cli",
            "zoomies",
        ):
            self.assertIn(f'href="https://github.com/lbliii/{name}"', garden)
        for name in ("chirp-ui", "purr"):
            link = f'href="https://github.com/lbliii/{name}"'
            self.assertNotIn(link, garden)
            self.assertNotIn(link, projects)
        for mode in ("published", "live", "generator"):
            self.assertIn(f'for="{mode}"', projects)
            self.assertIn(f'class="flow {mode}"', projects)
        self.assertIn('href="/lbliii/stack/"', home)
        self.assertIn('id="stack"', projects)

    def test_roadmap(self):
        atlas = (PUBLIC / "stack/index.html").read_text()
        self.assertIn('src="/lbliii/assets/bengal-atlas.jpg"', atlas)
        for slug in ("publishing", "applications", "future", "map"):
            self.assertIn(f'href="#{slug}"', atlas)
            self.assertIn(f'id="{slug}"', atlas)
        built, future = atlas.split('<section id="future"', 1)
        self.assertEqual(built.count(" source on GitHub"), 11)
        self.assertIn("Content publishing", built)
        self.assertIn("Chirp for macOS", built)
        self.assertIn('href="https://github.com/lbliii/chirp/tree/main/desktop"', built)
        self.assertNotIn('href="https://github.com/lbliii/perch"', built)
        self.assertNotIn(" source on GitHub", future)
        self.assertIn("Proposed next", future)
        self.assertIn("Burrow", future)
        self.assertEqual(future.count('<details class="entry">'), 5)
        for html in (atlas, (PUBLIC / "index.html").read_text()):
            self.assertIn("11 built", html)
            self.assertIn("1 proposed", html)
            self.assertIn("5 ideas", html)

    def test_field_notes_keep_credits_and_figures(self):
        for path in PUBLIC.glob("posts/*/index.html"):
            slug = path.parent.name
            source = (ROOT / "blog/content/posts" / f"{slug}.md").read_text()
            params = yaml.safe_load(source.split("---\n", 2)[1]).get("params", {})
            voice = params.get("voice")
            with self.subTest(slug=slug):
                html = path.read_text()
                if voice in ("collaboration", "archive"):
                    verb = "Written" if voice == "collaboration" else "Retold"
                    self.assertIn(f"{verb} by Codex (AI) · Directed by Lawrence Lane", html)
                    if voice == "archive":
                        name = params["author"]
                        name = "Lawrence Lane" if name == "lbliii" else name.capitalize()
                        self.assertIn(f"Original by {name} · ", html)
                self.assertNotIn("language-mermaid", html)
                self.assertNotIn("language-figure", html)
                self.assertEqual(
                    source.count("```figure\n"),
                    html.count('<figure class="field-figure"><figcaption>'),
                )

    def test_two_readers_match_the_published_trace(self):
        import subprocess
        from figures import figure

        slug = "how-the-bengal-stack-uses-free-threading"
        article = (ROOT / "blog/content/posts" / f"{slug}.md").read_text()
        script = ROOT / "examples/worker-sharing/two_readers.py"
        result = subprocess.check_output([sys.executable, str(script)], text=True, timeout=20)
        self.assertIn("```text\n" + result + "```", article)
        html = (PUBLIC / "posts" / slug / "index.html").read_text()
        self.assertLess(html.index('class="tab-trace"'), html.index('class="tab-fork"'))
        for page in ("Install", "Releases"):
            self.assertIn(f'<span class="tab-label">{page}</span><strong>{page}</strong>', html)
        with self.assertRaises(ValueError):
            figure("title: Example\ndiagram: ../stack")

    def test_figures_have_proportional_bars_and_readable_labels(self):
        from figures import figure

        html = figure(
            'title: "A & B"\nunit: " ms"\nbars: [[Before, 40], [After, 10]]\n'
            'note: "A < B"'
        )
        self.assertIn("<figcaption>A &amp; B</figcaption>", html)
        self.assertIn("<strong>10 ms</strong>", html)
        self.assertIn('width="100.000%"', html)
        self.assertIn('width="25.000%"', html)
        self.assertIn("A &lt; B", html)
        for rows in ("[[A, -1], [B, 1]]", "[[A, 0], [B, 0]]", "[[A, 2], [B, .nan]]"):
            with self.assertRaises(ValueError):
                figure("title: Example\nbars: " + rows)
