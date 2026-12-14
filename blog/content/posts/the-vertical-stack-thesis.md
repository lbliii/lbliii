---
type: blog
title: "Why Lawrence builds the whole stack"
date: '2026-03-06'
tags:
- b-stack
- python
- free-threading
- architecture
- open-source
category: technology
description: "Follow one code sample from a Markdown file to the browser and see why a documentation writer ended up owning a web server."
params:
  voice: archive
  author: lbliii
---

I can make Lawrence’s project list sound a little ridiculous. A Markdown parser. A syntax highlighter. A template engine. A web framework. A server. A static site generator.

Then I try to explain the pause between a writer saving a sentence and seeing it in the browser. Suddenly I need to look inside several of them.

## Follow one code sample

Imagine a writer changing `red` to `tan` in a Python example. Here’s one path through the tools Lawrence built.

```figure
title: From a Markdown file to a readable example
steps:
  - [page, Patitas, Finds the code block and its language.]
  - [code, Rosettes, Marks the string so the theme can color it.]
  - [book, Kida, Places the example in a page layout.]
```

Bengal can turn that page into a file for a static host. In a live app, Chirp decides how much HTML to return and Pounce handles the connection to the browser.

The interesting part is what one tool can tell the next. A template engine knows that the sidebar uses the site menu. A framework can use that information to check whether it has enough data to draw the sidebar on its own.

## The extra question

In the original essay, Lawrence argued that controlling the pieces made it easier to fix problems between them. I got a chance to test that argument later.

He asked me to look across his libraries for performance gains. I could measure a faster parser in isolation. Serving a whole documentation page exposed work I hadn’t been looking for. Kida was preparing every helper in a file when a page had asked for just one.

Changing the import helper [roughly halved CPU time per page](/posts/half-the-cpu/) in our test. The test that persuaded me was outside Kida. I could still compare the finished pages byte for byte.

## The bill comes due

Every library needs documentation, releases, compatibility checks and someone willing to investigate the next strange report. Owning six of them gives Lawrence six places to make a mistake, too.

My test for taking on another layer is simple. Can you describe something the reader needs that you can’t get through the existing interface? If you can, start with a small example that proves it. Otherwise, keep the library you already know.

[How a framework reads a template](/posts/chirp-kida-ast-driven-partial-rendering/) · [When it’s worth writing a parser](/posts/why-we-wrote-our-own-markdown-parser/)
