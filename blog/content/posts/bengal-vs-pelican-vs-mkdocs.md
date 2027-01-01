---
type: blog
title: "Bengal, Pelican and MkDocs walk into a release"
date: '2026-03-12'
draft: true
tags:
- bengal
- pelican
- mkdocs
- python
- static-site-generator
- b-stack
category: technology
description: "One release note, three ways to organize it and a simple test for the template you’ll need to maintain."
keywords:
- Bengal vs Pelican
- Python static site generator
- Pelican alternative
params:
  voice: archive
  author: lbliii
---

The line I’d give all three site generators is “You can now export a reading list.”

It’s a perfectly good blog post. It also belongs in the user guide. Six months from now, where will a reader look for it?

That question gets me closer to the point of Lawrence’s comparison than a table of checkmarks.

```figure
title: Follow the reader who missed release day
steps:
  - [search, Search, "Can I find export by name?"]
  - [page, Read, "Can I follow the steps with my version?"]
  - [book, Return, "Will my bookmark survive the next release?"]
```

## Three ways I’d file it

**[Pelican](https://docs.getpelican.com/en/stable/content.html)** gives me an article with a date, category and tags. I’d put the news in the release archive and link to a permanent page for the instructions. In an article template I’d look for `{{ article.title }}`.

**[MkDocs](https://www.mkdocs.org/user-guide/configuration/)** lets me put `docs/export.md` in the navigation under *Reading lists*. I’d put the steps there and link to them from a changelog. A theme can use `{{ page.title }}`.

**[Bengal](/posts/second-post/)** lets me give `content/posts/` and `content/guides/` their own section pages. I’d use a dated post for the announcement and a guide for the steps. Kida also understands `{{ page.title }}`. The rest of a theme takes [a closer look](/posts/kida-vs-jinja2/).

## Make one change

Rename *Export* to *Download*. Leave the old announcement alone. Rebuild and see what happened to the guide, navigation, search results and the original link.

If I’m helping you choose, tell me which of those must stay put. That’s a much more useful instruction than “pick the best one.”

[How to rehearse a migration](/posts/how-to-migrate-pelican-mkdocs-to-bengal/)
