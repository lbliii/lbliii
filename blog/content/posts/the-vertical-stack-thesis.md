---
type: blog
title: "Why I build the whole stack"
date: '2026-03-06'
tags:
- b-stack
- python
- free-threading
- architecture
- open-source
category: technology
description: "Follow one code sample from a Markdown file to the browser, and see why owning the structured representation between layers pays off."
params:
  author: lbliii
---

My project list can sound excessive at first glance: a Markdown parser, a syntax highlighter, a template engine, a web framework, an ASGI server, a typed page format and a documentation platform.

Then I try to explain what happens between saving one edited sentence and seeing it in a browser, or between writing one Markdown page and serving both a human reader and an AI agent. Suddenly the interesting problems sit in the seams between those layers.

## Follow one code sample

Imagine changing `red` to `tan` in a Python example. Here is how that sample moves through my stack:

```figure
title: From a Markdown file to a readable example
steps:
  - [page, Patitas, Parses the document into a typed tree and finds the code block.]
  - [code, Rosettes, Tokenizes the code so the theme can highlight it.]
  - [book, Kida, Renders the example inside a page layout.]
```

In a live app, [Chirp](https://github.com/lbliii/chirp) decides how much HTML to return and [Pounce](https://github.com/lbliii/pounce) handles the connection to the browser. For documentation, [Furatena](https://github.com/lbliii/furatena) builds the human site, the search index, the Markdown copies and the MCP tools from one catalog. (I also built Bengal, an earlier static site generator in this family, which is now paused while Furatena and the core libraries carry the work forward.)

## Passing structure instead of strings

The reason to own adjacent layers is what one tool can tell the next when it doesn't flatten everything to text.

Patitas hands Furatena an immutable syntax tree instead of raw HTML. Kida compiles a template and exposes which data each named block reads, so Chirp knows whether it has enough context to redraw a sidebar on its own. That same instinct, keeping one typed intermediate representation and compiling every surface from it, is how I build interfaces for coding agents too ([The IR is the product](/posts/the-ir-is-the-product/)).

Owning the stack also makes cross-layer performance work straightforward. You can speed up a parser in isolation and see no change on a real page. When I profiled a full documentation page served through Furatena, Chirp and Pounce, I found Kida wrapping every helper in an imported component file when the page had asked for one. Fixing that import helper [roughly halved CPU time per page](/posts/half-the-cpu/), and I could verify the finished pages byte for byte across the whole pipeline.

## The bill comes due

Every library needs tests, releases, documentation and someone to debug the next strange edge case. Owning six libraries gives me six places to introduce a bug.

My rule for taking on another layer is simple: can you name something the reader or the agent needs that you cannot get cleanly through the existing interface? If you can, prove it with a small example before writing a library. Otherwise, keep the library you already know.

[How Kida and Chirp inspect templates](/posts/kida-static-analysis-templates/) · [When it is worth writing a Markdown parser](/posts/why-we-wrote-our-own-markdown-parser/)
