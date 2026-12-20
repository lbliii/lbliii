"""Small, static figures for the Markdown archive, with a text equivalent for every mark."""

from html import escape
from math import isfinite
from pathlib import Path
import re

from kida import Environment
import yaml


# All drawings use the same 24-unit grid. Labels carry the meaning without SVG.
ICONS = {
    "page": "M5 2h9l5 5v15H5z M14 2v6h5 M8 12h8 M8 16h5",
    "code": "M7 6l-5 6 5 6 M17 6l5 6-5 6 M14 3l-4 18",
    "screen": "M2 4h20v14H2z M2 8h20 M5 6h1 M9 6h1 M9 21h6 M12 18v3",
    "clock": "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M12 6v6l4 2",
    "stack": "M2 7l10-5 10 5-10 5z M2 12l10 5 10-5 M2 17l10 5 10-5",
    "search": "M17 10a7 7 0 1 1-14 0 7 7 0 0 1 14 0 M15 15l6 6",
    "check": "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0 M7 12l3 3 7-7",
    "split": "M12 3v6 M4 19v-7q0-3 3-3h10q3 0 3 3v7 M1 16l3 3 3-3 M17 16l3 3 3-3",
    "list": "M3 5h1 M3 12h1 M3 19h1 M8 5h13 M8 12h13 M8 19h13",
    "pen": "M3 21l1-5L17 3l4 4L8 20z M14 6l4 4 M4 16l4 4",
    "book": "M12 6Q7 3 2 4v15q5-1 10 2 5-3 10-2V4q-5-1-10 2v15",
    "folder": "M2 5h7l2 3h11v12H2z M2 11h20",
}


def _step(icon, title, text):
    return (
        '<li><svg width="32" height="32" viewBox="0 0 24 24" aria-hidden="true">'
        f'<path d="{ICONS[icon]}"/></svg>'
        f'<strong>{escape(title)}</strong><span>{escape(text)}</span></li>'
    )


def _bar(label, value, unit, maximum):
    width = 100 * value / maximum
    return (
        f'<li><span>{escape(label)}</span><strong>{value:,}{escape(unit)}</strong>'
        '<svg width="100%" height="10" aria-hidden="true">'
        f'<rect width="{width:.3f}%" height="10"/></svg></li>'
    )


def figure(source):
    spec = yaml.safe_load(source)
    title = escape(spec.pop("title"))
    note = escape(spec.pop("note", ""))
    if "diagram" in spec:
        diagram = spec.pop("diagram")
        if spec or diagram not in ("shared-bookmark", "separate-bookmarks"):
            raise ValueError(f"Unknown diagram or fields for {title}")
        path = Path(__file__).parent / "site/templates/figures" / f"{diagram}.html"
        markup = Environment().from_string(path.read_text(encoding="utf-8")).render()
        return (
            f'<figure class="field-figure"><figcaption>{title}</figcaption>'
            + "".join(line.strip() for line in markup.splitlines())
            + (f"<small>{note}</small>" if note else "")
            + "</figure>"
        )
    if "steps" in spec:
        style = "steps"
        rows = spec.pop("steps")
        if len(rows) != 3:
            raise ValueError(f"Expected three steps for {title}")
        items = [_step(*row) for row in rows]
    else:
        style = "bars"
        rows = spec.pop("bars")
        unit = spec.pop("unit", "")
        if not rows or not all(
            type(n) in (int, float) and isfinite(n) and n >= 0 for _, n in rows
        ) or not max(n for _, n in rows):
            raise ValueError(f"Invalid chart scale for {title}")
        maximum = max(n for _, n in rows)
        items = [_bar(label, n, unit, maximum) for label, n in rows]
    if spec or len(items) < 2:
        raise ValueError(f"Check the fields and rows for {title}")
    caption = f"<small>{note}</small>" if note else ""
    return (
        f'<figure class="field-figure"><figcaption>{title}</figcaption>'
        f'<ol class="{style}">{"".join(items)}</ol>{caption}</figure>'
    )


def render_figures(body):
    return re.sub(
        r"^```figure\n(.+?)^```[ \t]*$", lambda m: figure(m[1]), body, flags=re.M | re.S
    )
