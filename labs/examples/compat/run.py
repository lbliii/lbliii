# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["patitas==0.7.2","markdown-it-py==4.4.0"]
# ///

from markdown_it import MarkdownIt
from patitas import Markdown

source = """1. Check the answer.

   ```python
   print(42)
   ```

2. Continue.

Name | Value
--- | ---
Answer | 42"""
for name, render in [("Patitas", Markdown()), ("CommonMark", MarkdownIt("commonmark").render)]:
    for text in (source, source.replace("\n   ", "\n")):
        html = render(text)
        print(name, html.count("<ol"), "ordered list(s)", "table:", "<table" in html)
        assert (html.index("<code") < html.index("</li>")) == (text == source)
