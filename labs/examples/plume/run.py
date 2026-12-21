# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["plume-pages==0.4.0"]
# ///
from html.parser import HTMLParser
from plume import Page

class Button(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag == "button":
            self.label = dict(attrs)["aria-label"]

source = '@plume 1\ntitle = "Field log"\n\n@layout\n<button aria-label="Read field log">Read</button>'
for version in (source, source.replace("Read field log", "Read journal")):
    markup = Page.from_string(version).render()
    assert ">Read</button>" in markup
    button = Button()
    button.feed(markup)
    print(button.label)

# A minimal two-page journal. Check which edit can be staged for /field alone.
from pathlib import Path
from tempfile import TemporaryDirectory
from plume.edit import assemble, review


def page(text):
    return '@plume 1\ntitle = "Journal"\n\n@layout\n' + text + '\n'


with TemporaryDirectory() as directory:
    root = Path(directory) / "journal"
    (root / "_components").mkdir(parents=True)
    (root / "field").mkdir()
    (root / ".plume-site.json").write_text('{"version":1,"files":[],"styles":[],"scripts":[],"routes":{"home":"/","field":"/field"}}')
    (root / "_layout.plume").write_text(page("{{ masthead() }}{% block content %}{% end %}"))
    (root / "_components/masthead.plume").write_text(page(
        '{% def masthead() %}<header><a href="/">Ridge journal</a></header>{% end %}'))
    (root / "page.plume").write_text(page("<main>Home</main>"))
    (root / "field/page.plume").write_text(page("<main>First light.</main>"))
    for old, new, views in [("First light.", "Daybreak.", ["/field"]),
                            ("Ridge journal", "Trail journal", ["/", "/field"])]:
        draft = Path(directory) / (old + ".plume-edit")
        assemble(root, draft)
        text = draft.read_text()
        assert text.count(old) == 1
        draft.write_text(text.replace(old, new))
        report = review(root, draft)
        assert report["views"] == views and len(report["owners"]) == 1
        print(new, report["owners"], views)
        candidate = Path(directory) / ("copy-" + old)
        try:
            review(root, draft, candidate, report["owners"], ["/field"])
        except ValueError as error:
            assert str(error) == "Unapproved views: /" and "/" in views
            assert not candidate.exists()
            print(error)
        else:
            assert views == ["/field"] and candidate.is_dir()
            print("Staged entry")
