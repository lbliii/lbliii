---
title: "Troubleshoot Python documentation builds"
description: "Trace missing Markdown sections, code colors, Jupyter charts and incorrect agent citations from the source file to the published guide."
---

Compare one heading in the Markdown file, the generated HTML and the search result. If the heading disappears during rendering, [inspect the parser output](/markdown-ast-explorer/). If only search is wrong, [check the deployed index](https://furatena.dev/docs/get-started/first-github-pages-deploy/#why-does-documentation-search-still-show-the-old-version).

```text
source file → parsed sections → published HTML → search result
     ↑              ↑                ↑                ↑
 saved output    boundaries       markup          source rank
```

## The README cuts off a code example

Find the last line you kept. Does the next one start with `##` inside a shell block? A text split can mistake a comment for the next section. [Extract one section with Patitas](https://lbliii.github.io/patitas/use-cases/outline/#extract-a-markdown-section-between-headings) and compare the last line with the original. If you already use markdown-it-py, [compare the two parsers](https://lbliii.github.io/patitas/docs/about/comparison/) before replacing your token walk.

If a code block splits two numbered steps, [compare the Markdown outlines](/markdown-compatibility-checker/) before and after indenting the fence.

## The code is there but the colors are gone

Inspect one keyword in the published HTML. Plain text points back to the highlighter. If the keyword already has a class, inspect the CSS rule and the wrapper it expects. [Trace the missing colors](https://lbliii.github.io/rosettes/docs/styling/css-classes/#why-python-markdown-code-blocks-have-no-colors) or [move a Pygments example to Rosettes](https://lbliii.github.io/rosettes/docs/tutorials/migrate-from-pygments/).

If the theme changes line spacing, [align the gutter and the highlighted source](https://lbliii.github.io/rosettes/docs/highlighting/line-highlighting/#why-do-line-numbers-drift-after-i-apply-a-pygments-theme) on a narrow screen.

## A chart appears only inside Jupyter

Check the saved notebook before editing the layout. Can you find the image in the cell’s output? [Inspect a Plotly cell and save a PNG fallback](https://lbliii.github.io/bengal/docs/build-sites/write/authoring/notebooks/#why-a-jupyter-chart-disappears-on-a-static-page). When [moving a MkDocs site to Bengal](https://lbliii.github.io/bengal/docs/tutorials/migration/from-mkdocs/), keep the original page open so you can check the chart and its public URL together.

## The example command rejects a name

Paste the command exactly as printed. A one-command Typer app can read the verb as the first argument. [Follow the word that fills the name field](https://lbliii.github.io/milo-cli/docs/get-started/migrate-existing-cli/from-typer/#why-typer-reports-an-unexpected-extra-argument), then run the same greeting through Milo if you’re exposing it as an MCP tool. Check the published command against the tool’s required arguments.

If the CLI works but the host drops an argument, [check the MCP input schema](/mcp-schema-validator/) for the required name and the type of each flag.

## The guide is right but the agent cites another page

Ask one fixed question and write down the URL you expect. [Compare a missed source with a correct empty result](https://furatena.dev/agents/#why-an-agent-cites-the-wrong-page). If you’re [moving MDX into Furatena](https://furatena.dev/docs/operations/migrate-from-js-docs/), keep that question as a check after conversion. Open the returned page and look for the actual answer.

When the result itself is old, [follow one heading from Markdown through the Pages artifact](https://furatena.dev/docs/get-started/first-github-pages-deploy/#why-does-documentation-search-still-show-the-old-version).

If the generated file is right and only the running app fails, [follow the request through the Python web stack](/python-web-troubleshooting/).

[Try the Python tools and examples](/python-developer-tools/) or [inspect the benchmark data](/python-benchmarks/).
