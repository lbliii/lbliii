"""The gallery remains navigable and supplies working downloads without scripts."""
from pathlib import Path
from zipfile import ZipFile
import unittest

from labs.catalog import BASE, LABS
from labs.comparisons import CASES
from labs.studies import STUDIES, paired_charts

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "dist/lbliii"

class LabTests(unittest.TestCase):
    def test_gallery_destinations(self):
        gallery = (SITE / "python-developer-tools/index.html").read_text()
        for key, lab in LABS.items():
            with self.subTest(key=key):
                self.assertIn(f'href="/lbliii/{lab.slug}/"', gallery)
                html = (SITE / lab.slug / "index.html").read_text()
                self.assertIn(f'data-lab="{key}"', html)
                self.assertIn('src="/lbliii/assets/labs/main.js"', html)
                self.assertIn(f'/assets/labs/{key}.png', html)
                self.assertIn(lab.guide, html)
                self.assertIn('uv run --python 3.14t --script run.py', html)
                with ZipFile(SITE / f"assets/labs/{key}.zip") as archive:
                    self.assertIsNone(archive.testzip())
                    self.assertIn("run.py",archive.namelist())
                    for filename in archive.namelist():
                        self.assertFalse(filename.endswith((".pem",".pyc")))
                        expected = (ROOT / "labs/examples" / key / filename).read_bytes()
                        self.assertEqual(archive.read(filename),expected)

    def test_comparison_paths(self):
        gallery = (SITE / "python-developer-tools/index.html").read_text()
        for key, case in CASES.items():
            with self.subTest(key=key):
                slug = LABS[key].slug
                self.assertIn(f'href="/lbliii/{slug}/#compare"', gallery)
                page = (SITE / slug / "index.html").read_text()
                self.assertEqual(page.count('id="compare"'), 1)
                self.assertEqual(page.count('type="radio" name="case"'), 2)
                self.assertIn('href="#example"', page)
                self.assertNotEqual(case.right_a, case.right_b)
                for text in (case.question, case.left_a, case.right_a, case.left_b, case.right_b):
                    self.assertIn(text, page)
                guide = case.guide if case.guide.startswith("https:") else BASE + case.guide
                self.assertIn(f'href="{guide}"', page)
                self.assertIn(f'href="/lbliii/assets/labs/{key}.zip"', page)

    def test_research_links_and_values(self):
        index = (SITE / "python-benchmarks/index.html").read_text()
        for slug, study in STUDIES.items():
            with self.subTest(slug=slug):
                self.assertIn(f'href="/lbliii/{slug}/"',index)
                html = (SITE / slug / "index.html").read_text()
                for rows in paired_charts(slug):
                    for row in rows:
                        self.assertIn(f"<b>{row['value']}</b>",html)
                self.assertIn("repeat.json",html)
                self.assertIn("results.json",html)
        self.assertEqual((SITE / "assets/labs/results.json").read_bytes(),
                         (ROOT / "labs/research/results.json").read_bytes())
        self.assertEqual((SITE / "assets/labs/repeat.json").read_bytes(),
                         (ROOT / "labs/research/repeat.json").read_bytes())
        with ZipFile(SITE / "assets/labs/benchmarks.zip") as suite:
            self.assertEqual(set(suite.namelist()),{"health.py","run.py","README.md"})
