# Building the profile

GitHub renders README.md on the profile. GitHub Pages serves a Furatena export at [lbliii.github.io/lbliii/](https://lbliii.github.io/lbliii/). The two surfaces share project links and a bio.

## Local review

Use uv and free-threaded CPython 3.14. From the repository root run

```sh
export PYTHON_GIL=0
uv sync --locked --python 3.14t
npm ci --prefix labs --ignore-scripts --no-audit --no-fund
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

The Bengal Project roadmap lives in `site/bengal.plume`. Edit the two lists of built tools and the list of ideas there. The build renders the page at `/stack/` and reuses its progress block on the homepage. The three islands in `site/assets/bengal-atlas.jpg` are an AI-generated engraving. Their chapter links work without JavaScript.

The Projects page keeps its library marks and request diagrams in `site/templates/stack.html`. The two-color library marks are artwork for this site. The Furatena symbol adapts its existing paired figures. The three diagrams use native radio buttons and CSS, so readers can follow a path without a JavaScript runtime. Each diagram shows a typical path through selected libraries, not a package dependency graph.

## Reviewing a connected change

Use a single claim a reader can check. On this site the cover says I built the tools that publish it. The blueprint follows one heading all the way from Markdown to its live anchor. That connection is the part to protect when editing the art, copy or build.

- Keep shared navigation in `site/templates/shell.html`. The cover uses `cover.css`, inner pages use `site.css`, and both load `edition.css`. Keep the warm paper, ink and orange consistent. The pen and orrery identify sections. Keep the article body quiet enough for a long read.
- Generate demonstrations from the library under discussion. `cover_examples.py` runs Milo, Kida and Patitas during the build. `site/templates/examples.html` displays the two captured states. The browser switches states without executing Python. Keep example text escaped and verify the compiled page still shows literal template syntax.
- Give an essay a concrete entry point in `site/featured.yaml`. The cover uses the list in order and skips any essay excluded from that build. A question about reading the clock leads into the Blood article. Keep the canonical title, author and date on the article and in the archive. Distinguish experiments from shipped fixes.
- Check the reader’s route on a wide and a narrow screen. Open **How this site works**, choose Kida, then follow the heading into the article. Check its contents link, go back to Writing, search for a topic, clear the search, and open a different article. Check a code block, a long title, the project list, the tools gallery and résumé print styles.
- Build the public export as well as the file preview. Verify that only public writing appears in the feed and sitemap, that internal links work under the project prefix, and that preview links stay local. The preview bundles the lab code into one classic script for local files. Production retains the split modules.

Run the same discovery audit as Pages after a production build.

```sh
node --test labs/troubleshooting.test.mjs
python3 -I .github/discovery/test_audit.py
python3 -I .github/discovery/audit.py dist/lbliii https://lbliii.github.io/lbliii/ --baseline .github/discovery/baseline.json
```

## Writing a field note

Write in Lawrence’s first-person voice with `params.author: lbliii` and omit `params.voice`. Preserve the original date and URL when editing an existing post.

Show a decision, the experiment it changed and the cost of a wrong answer. Paraphrase direction unless there’s an approved quote. Label hypothetical prompts and examples. Give a benchmark its workload, units, comparison and limitations. Distinguish historical numbers from a fresh run. Keep long examples inside `<details>` with a short `<summary>` and a blank line before the Markdown.

Use a fenced `figure` block for a diagram or chart. The build emits accessible labels and static SVG without a browser script.

```figure
title: From edit to preview
steps:
  - [pen, Write, Save the new text.]
  - [page, Render, Prepare the changed page.]
  - [screen, Verify, Read the new sentence in the browser.]
```

Use three steps with icons from `figures.py`. Quote labels containing commas or YAML punctuation. For a bar chart replace `steps` with `bars` containing pairs such as `[Before, 40]` and `[After, 10]`. Add `unit: " ms"` and a `note` describing the measurement. All bars share a zero baseline and one scale.

For the two-reader field note, use `diagram: shared-bookmark` to trace the overwrite or `diagram: separate-bookmarks` to show the fixed tabs. The Kida templates in `site/templates/figures` render at build time. Register any new names in `figures.py` before using them.

## Link previews

Edit the homepage title and description in `site/pages/_index.md`. The title
uses `Name — Specialty & Focus` for the two blocks on the homepage card.
Orbit uses each page’s title, the local fonts and the Bengal illustration
to build a 1200 × 627 JPEG next to its HTML. The shell links to that card
in Open Graph and X metadata. The public sitemap lists just the published
pages. Draft previews have no sitemap.

Inspect `dist/lbliii/share.jpg` and a long article title before publishing.
After deployment, use [LinkedIn Post Inspector](https://www.linkedin.com/post-inspector/)
with the public page URL to refresh cached metadata.
