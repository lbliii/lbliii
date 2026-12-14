# Building the profile

GitHub renders README.md on the profile. GitHub Pages serves a Furatena export at [lbliii.github.io/lbliii/](https://lbliii.github.io/lbliii/). The two surfaces share project links and a bio.

## Local review

Use uv and free-threaded CPython 3.14. From the repository root run

```sh
export PYTHON_GIL=0
uv sync --locked --python 3.14t
uv run --locked python build.py --drafts
```

Open `preview/lbliii/index.html` directly. The preview uses relative file links and marks pages noindex. Draft posts appear in the index with a Draft label. The feed always omits drafts.

## Publishable output

```sh
export PYTHON_GIL=0
uv run --locked python build.py
uv run --locked python -m unittest discover -s tests
uv run --locked python -m http.server --bind 127.0.0.1 --directory dist 8000
```

Visit [the local site](http://127.0.0.1:8000/lbliii/). The production export uses the Pages project prefix. The build re-creates its own output, so keep hand-authored files outside dist and preview.

The workflow checks pull requests and deploys only from main. Keep unapproved drafts local. The Pages output excludes drafts, but any source pushed to this public repository is readable on GitHub. To publish a post, review the copy and date, remove `draft: true`, and rebuild. Check related links when publishing articles individually.

## Editorial sources

- Write articles in `blog/content/posts`. Keep the filename stable for old links. Use title, description, a quoted YYYY-MM-DD date, tags, and params.author. The original bylines are preserved.
- Update the bio, selected work, and contact links in `site/pages`. The résumé is designed for Print / Save PDF.
- The Orbit theme lives in `site/templates` and `site/assets`. Furatena's vanilla layout supplies fallbacks. The Kida templates, navigation, illustrations, and typography are site-owned.
- The build translates legacy Bengal tabs into labeled sections and list tables into Markdown. Furatena parses the documents, freezes the catalog, and renders HTML. Only the selected profile pages, tag pages, articles, feed, and local assets go to Pages. Legacy Bengal configuration is retained for reference.
- Newsreader and Outfit are self-hosted under the SIL Open Font License. Their notices ship with the site. The leaping Bengal illustration was generated for this theme.

The Bengal stack section lives in `site/templates/stack.html`. The two-color library marks are artwork for this site. The Furatena symbol adapts its existing paired figures. The three diagrams use native radio buttons and CSS, so readers can follow a path without a JavaScript runtime. Each diagram shows a typical path through selected libraries, not a package dependency graph.
