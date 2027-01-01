"""Export the profile with Furatena. Only the explicit preview includes drafts."""

from __future__ import annotations

import argparse
import datetime as dt
from email.utils import format_datetime
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

import yaml
from kida import Environment
from plume import Page

from cards import ShareCards
from cover_examples import examples
from figures import render_figures
from labs import publish as labs

ROOT = Path(__file__).resolve().parent
SITE = ROOT / "site"
PREFIX = "/lbliii"
URL = "https://lbliii.github.io" + PREFIX


def legacy_markup(body):
    """Translate the archive's Bengal directives for readers without JS."""
    body = re.sub(r"^# [^\n]+\n", "", body.lstrip(), count=1)
    body = body.replace("](/blog/posts/", "](/posts/")
    # Early posts used anonymous closers, later ones named both levels.
    body = (
        re.sub(
            r"^:::\{tab-set\}.*?^:::\n:::$",
            lambda m: m[0].replace("\n:::\n", "\n\n").removesuffix(":::"),
            body,
            flags=re.M | re.S,
        )
        if ":::{/tab-set}" not in body
        else body
    )
    body = re.sub(r"^:::\{tab-item\} (.+)$", r"\n**\1**\n", body, flags=re.M)
    body = re.sub(r"^:::\{/?tab-set\}$|^:::\{/tab-item\}$", "", body, flags=re.M)

    def table(match):
        rows = []
        for line in match[2].splitlines():
            if line.startswith("* - "):
                rows.append([])
            if line.startswith(("* - ", "  - ")):
                rows[-1].append(line[4:].replace("|", "\\|"))
        rows.insert(1, ["---"] * len(rows[0]))
        return (
            "**"
            + match[1]
            + "**\n\n"
            + "\n".join("| " + " | ".join(row) + " |" for row in rows)
        )

    return re.sub(r"^:::\{list-table\} (.+)\n([\s\S]*?)^:::$", table, body, flags=re.M)


def tag_slug(tag):
    return "tags/" + re.sub("[^a-z0-9]+", "-", tag.lower()).strip("-")


def prepare(app, drafts):
    content = app / "content"
    shutil.copytree(SITE / "pages", content)
    shutil.copytree(SITE / "templates", app / "templates")
    shutil.copy(SITE / "docs.yaml", app)
    titles = {}
    for source in sorted(content.glob("*.md")):
        slug = "" if source.stem == "_index" else source.stem
        titles[slug] = yaml.safe_load(source.read_text().split("---\n", 2)[1])["title"]

    def page(slug, title, description, body, **extra):
        dest = content / (slug + ".md")
        if slug == "posts":
            dest = content / "posts/_index.md"
        dest.parent.mkdir(parents=True, exist_ok=True)
        metadata = dict(title=title, description=description, **extra)
        dest.write_text(
            "---\n" + yaml.safe_dump(metadata, allow_unicode=True) + "---\n\n" + body
        )
        titles[slug] = title

    # Orbit provides the site shell. Keep rendered Plume content literal
    # when Furatena compiles the surrounding Kida templates.
    labs.prepare(page, app / "templates")
    milo, kida, patitas = examples()
    sample_template = (SITE / "templates/examples.html").read_text()
    samples = Environment().from_string(sample_template).render(
        milo=milo, kida=kida, patitas=patitas
    )
    # The Kida demo itself displays template expressions. Never evaluate them again.
    (app / "templates/samples.html").write_text("{% raw %}" + samples + "{% endraw %}")
    atlas = Page.load(SITE / "bengal.plume")
    page("stack", atlas.title, atlas.document.meta.description, "")
    for name, html in (("atlas", atlas.render()), ("progress", atlas.render_block("progress"))):
        (app / f"templates/{name}.html").write_text("{% raw %}" + html + "{% endraw %}")

    notes = []
    for source in sorted((ROOT / "blog/content/posts").glob("*.md")):
        if source.stem == "_index":
            continue
        _, raw, body = source.read_text().split("---\n", 2)
        data = yaml.safe_load(raw)
        if (
            data.get("visibility", "public") != "public"
            or data.get("private")
            or data.get("status", "published") not in {"published", "public", "draft"}
        ):
            continue
        draft = data.get("draft") or data.get("status") == "draft"
        if draft and not drafts:
            continue
        date = dt.date.fromisoformat(str(data["date"]))
        author = data.get("params", {}).get("author", "lbliii")
        author = "Lawrence Lane" if author == "lbliii" else author.capitalize()
        slug = "posts/" + source.stem
        label = "Draft" if draft else date.strftime("%b %d, %Y")
        tags = data.get("tags", [])
        voice = data.get("params", {}).get("voice")
        byline_date = label
        if voice == "collaboration":
            credit = "Written by Codex (AI) · Directed by Lawrence Lane"
        elif voice == "archive":
            credit = "Retold by Codex (AI) · Directed by Lawrence Lane"
            byline_date = f"Original by {escape(author)} · {label}"
        else:
            credit = escape(author)
        series = data.get("series")
        if series and series.get("id") == "nogil":
            byline_date += f" · Part {int(series['part'])} of {int(series['total'])}"
        byline = (
            f'<div class="note-credit">{credit}<span>{byline_date}</span></div>\n\n'
        )
        topics = " · ".join(
            f'<a href="/{tag_slug(tag)}/">{escape(tag)}</a>' for tag in tags
        )
        related = f"\n\n<p>More on {topics}</p>\n" if topics else ""
        page(
            slug,
            data["title"],
            data["description"],
            byline + render_figures(legacy_markup(body)) + related,
            tags=tags,
            date=date.isoformat(),
        )
        notes.append(
            dict(
                slug=slug,
                title=data["title"],
                description=data["description"],
                date=date,
                label=label,
                tags=tags,
                draft=draft,
            )
        )

    # The same visibility check controls the archive and the cover.
    selected = []
    for story in yaml.safe_load((SITE / "featured.yaml").read_text()):
        if story["slug"] in titles:
            selected.append(dict(story, number=f"{len(selected) + 1:02}"))
    feature = (SITE / "templates/featured-notes.html").read_text()
    rendered = Environment().from_string(feature).render(notes=selected)
    (app / "templates/featured.html").write_text("{% raw %}" + rendered + "{% endraw %}")
    notes.sort(key=lambda post: post["date"], reverse=True)

    def listing(items):
        return "\n".join(
            f"- `{p['label']}` [{p['title']}](/{p['slug']}/)" for p in items
        )

    archive = []
    for note in notes:
        terms = " ".join([*note["tags"], note["description"]])
        archive.append(
            f'<li data-find="{escape(terms)}"><code>{note["label"]}</code> '
            f'<a href="/{note["slug"]}/">{escape(note["title"])}</a></li>'
        )
    page(
        "posts",
        "Field notes on developer tools, agents and documentation",
        "Experiments in developer tools, from tracing generated documentation to testing how agents choose a tool.",
        "<ul>\n" + "\n".join(archive) + "\n</ul>",
    )
    topics = yaml.safe_load((SITE / "topics.yaml").read_text())
    for tag in sorted({t for p in notes for t in p["tags"]}):
        slug = tag_slug(tag)
        items = listing([p for p in notes if tag in p["tags"]])
        topic = topics.get(slug.removeprefix("tags/"))
        if topic:
            title, summary, href, label = topic
            body = f"{summary}\n\n[{label}]({href})\n\n## Related field notes\n\n{items}"
            page(slug, title, summary, body)
        else:
            page(slug, tag, "Articles tagged " + tag, items)
    return titles, notes


def sitemap(slugs, dest):
    root = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for slug in sorted(slugs):
        link = f"{URL}/{slug}/" if slug else URL + "/"
        ET.SubElement(ET.SubElement(root, "url"), "loc").text = link
    ET.ElementTree(root).write(dest / "sitemap.xml", encoding="utf-8", xml_declaration=True)


def rss(notes, dest):
    rss = ET.Element("rss", version="2.0")
    channel = ET.SubElement(rss, "channel")
    ET.SubElement(channel, "title").text = "Lawrence Lane · Field notes"
    ET.SubElement(channel, "link").text = URL + "/posts/"
    ET.SubElement(channel, "description").text = "Writing on developer tools, agents and documentation."
    for post in notes:
        if post["draft"]:
            continue
        item = ET.SubElement(channel, "item")
        for key in ("title", "description"):
            ET.SubElement(item, key).text = post[key]
        link = URL + "/" + post["slug"] + "/"
        ET.SubElement(item, "link").text = link
        ET.SubElement(item, "guid").text = link
        stamp = dt.datetime.combine(post["date"], dt.time(), dt.UTC)
        ET.SubElement(item, "pubDate").text = format_datetime(stamp, usegmt=True)
    ET.ElementTree(rss).write(dest / "rss.xml", encoding="utf-8", xml_declaration=True)


class CheckLinks(HTMLParser):
    def __init__(self, root):
        super().__init__()
        self.root = root
        self.errors = set()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for attr in ("href", "src"):
            url = urlsplit(attrs.get(attr, ""))
            if url.netloc or url.scheme or not url.path:
                continue
            path = unquote(url.path)
            if not path.startswith(PREFIX + "/"):
                self.errors.add(path)
                continue
            target = self.root / path[len(PREFIX) + 1 :]
            if target.is_dir():
                target /= "index.html"
            if not target.is_file():
                self.errors.add(path)


def make_offline(root):
    """Make a draft proof navigable by opening index.html from disk."""
    for file in root.rglob("*.html"):

        def relative(match):
            path, sep, fragment = match[2].partition("#")
            target = root / path
            if target.is_dir():
                target /= "index.html"
            return (
                match[1] + os.path.relpath(target, file.parent) + sep + fragment + '"'
            )

        file.write_text(
            re.sub(
                r'((?:href|src)=")' + PREFIX + r'/([^"]*)"', relative, file.read_text()
            )
        )


def portfolio_card(html, slug, title):
    """Pair the final Orbit page with its own JPEG instead of the export's PNGs."""
    before, start, rest = html.partition("<!-- export-card -->")
    _, end, after = rest.partition("<!-- /export-card -->")
    if not start or not end:
        raise ValueError(f"Missing export card metadata for /{slug}")
    kind = "article" if slug.startswith("posts/") else "website"
    image = escape(f"{URL}/{slug + '/' if slug else ''}share.jpg")
    alt = escape(f"{title} · A Bengal cat leaps across a vermilion sun.")
    schema = json.dumps({
        "@context": "https://schema.org",
        "@type": "WebPage" if slug else "WebSite",
        "name": title,
        "url": f"{URL}/{slug + '/' if slug else ''}",
    }).replace("<", "\\u003c")
    return before + f'''<script type="application/ld+json">{schema}</script>
  <meta property="og:type" content="{kind}">
  <meta property="og:image" content="{image}">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="627">
  <meta property="og:image:alt" content="{alt}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:image" content="{image}">
  <meta name="twitter:image:alt" content="{alt}">''' + after


class Contents(HTMLParser):
    """Use the final heading IDs, including duplicate slugs and inline formatting."""

    def __init__(self):
        super().__init__()
        self.anchor = None
        self.items = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag == "h2":
            self.anchor = dict(attrs).get("id")
            self.text = []

    def handle_data(self, data):
        if self.anchor:
            self.text.append(data)

    def handle_endtag(self, tag):
        if tag == "h2" and self.anchor:
            label = escape("".join(self.text))
            self.items.append(f'<a href="#{escape(self.anchor)}">{label}</a>')
            self.anchor = None

    def render(self):
        if len(self.items) < 2:
            return ""
        links = "\n".join(self.items)
        return (
            f'<details class="toc-small"><summary>On this page</summary>{links}</details>'
            f'<aside class="contents"><b>On this page</b>{links}</aside>'
            '<div class="meter" aria-hidden="true"></div>'
        )


def static_html(html):
    """Omit the reader runtime and search scripts from the standalone profile."""
    if "<!-- contents -->" in html:
        contents = Contents()
        contents.feed(html)
        html = html.replace("<!-- contents -->", contents.render())
    html = re.sub(
        r"<script\b[^>]*>.*?</script>|<meta name=\"htmx-config\"[^>]*>",
        "",
        html,
        flags=re.S,
    )
    return html.replace(
        "</body>", f'<script defer src="{PREFIX}/assets/edition.js"></script></body>'
    )


def build(drafts):
    base = ROOT / ("preview" if drafts else "dist")
    dest = base / "lbliii"
    with tempfile.TemporaryDirectory(dir=ROOT) as work:
        app = Path(work)
        titles, notes = prepare(app, drafts)
        export = app / "public"
        subprocess.run(
            [
                str(Path(sys.executable).with_name("fura")),
                "--app-root",
                str(app),
                "build",
                "--full",
                "--base-path",
                PREFIX,
                "--base-url",
                "https://lbliii.github.io",
                str(export),
            ],
            check=True,
        )
        output = app / "output"
        shutil.copytree(SITE / "assets", output / "assets")
        for weight in (400, 600):
            shutil.copy(
                ROOT / f"blog/assets/fonts/outfit-{weight}.woff2", output / "assets"
            )
        # Pages serves this at the missing URL, including deeply nested paths.
        (output / "404.html").write_text(static_html((export / "404.html").read_text()))
        # Publish only the portfolio routes. The static reader needs no Chirp runtime.
        labs.assets(output, offline=drafts)
        cards = ShareCards(output / "assets")
        for slug, title in titles.items():
            target = output / slug / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            html = (export / slug / "index.html").read_text()
            html = labs.decorate(static_html(html), offline=drafts)
            if drafts:
                html = html.replace(
                    "<head>", '<head><meta name="robots" content="noindex">'
                )
            target.write_text(portfolio_card(html, slug, title))
            cards.render(slug, title, target.with_name("share.jpg"))
        if not drafts:
            sitemap(titles, output)
        rss(notes, output)
        (output / ".nojekyll").touch()
        checker = CheckLinks(output)
        for file in output.rglob("*.html"):
            html = file.read_text()
            if html.count("<h1") != 1 or "<p>:::" in html or ":::\n:::" in html:
                raise ValueError(
                    f"Check the heading or directive markup in {file.relative_to(output)}"
                )
            checker.feed(html)
        if checker.errors:
            raise ValueError(f"Broken local links: {sorted(checker.errors)}")
        if drafts:
            make_offline(output)
        base.mkdir(exist_ok=True)
        if dest.exists():
            if not (dest / ".nojekyll").is_file():
                raise ValueError(f"Unexpected files at {dest}")
            dest.rename(app / "previous")
        output.rename(dest)
        print(f"Built {len(notes)} essays at {dest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--drafts", action="store_true", help="Include drafts in preview/ only"
    )
    build(parser.parse_args().drafts)
