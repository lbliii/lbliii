# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["rosettes==0.2.1"]
# ///
from pathlib import Path
from rosettes import highlight

samples = {"python": "def total(price, tax):\n    return price + tax\n\nprint(total(20, 3))",
           "javascript": "function total(price, tax) {\n  return price + tax;\n}\nconsole.log(total(20, 3));",
           "sql": "SELECT price + tax AS total\nFROM receipts\nWHERE price > 0;"}
if __name__ == "__main__":
    for lang, source in samples.items():
        result = highlight(source, lang)
        Path(f"{lang}.html").write_text(result, encoding="utf-8")
        print(lang, result[:100])

    # Does the selector from our old theme, .highlight .kd, still match def?
    for style in ("semantic", "pygments"):
        fragment = highlight(samples["python"], "python", css_class_style=style)
        matches = 'class="highlight"' in fragment and 'class="kd">def</span>' in fragment
        print(style, "matches .highlight .kd:", matches)
        assert matches == (style == "pygments")
        Path(f"python-{style}.html").write_text(fragment, encoding="utf-8")
