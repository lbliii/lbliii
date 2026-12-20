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
