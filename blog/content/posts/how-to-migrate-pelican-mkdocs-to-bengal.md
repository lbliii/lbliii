---
type: blog
title: "Moving from Pelican or MkDocs to Bengal, one bookmark at a time"
date: '2026-03-16'
draft: true
tags:
- bengal
- pelican
- mkdocs
- python
- migration
- b-stack
category: technology
description: "A small migration rehearsal that protects old links, draft visibility and the order of a guide."
keywords:
- migrate Pelican
- MkDocs to Bengal
params:
  voice: archive
  author: lbliii
---

If Lawrence handed me a thousand articles to migrate, I’d ask him to pick three. A popular post, a guide buried three levels deep and a draft that must stay private.

Those three pages give me something a directory full of converted files can’t. I can tell whether the move worked.

```figure
title: Rehearse the move in a separate folder
steps:
  - [list, Record, Save the old URLs and the expected navigation.]
  - [folder, Translate, Copy a few pages into a new Bengal site.]
  - [check, Compare, Follow old links and look for the draft in the output.]
```

## Start with the content

For [Pelican](https://docs.getpelican.com/en/stable/content.html), I’d copy an article into `content/posts/first-snow.md` in a [fresh blog](/posts/second-post/). A `Title`, `Date` and comma-separated `Tags` become YAML at the top of the file.

```yaml
---
title: First Snow
date: '2026-03-15'
tags: [weather, walking]
---
```

Keep the original category if readers use it. Carry `Status: draft` over as `draft: true`. Use invented text for the rehearsal and keep real private material out of the public repository.

For [MkDocs](https://www.mkdocs.org/user-guide/configuration/), I’d copy `docs/guides/setup.md` to `content/docs/guides/setup.md`. Give the section an `_index.md`. Translate the order in `nav` into page weights like `weight: 10` and `weight: 20`. Check the sidebar with the guide open.

## Keep the old address book

In the Bengal 0.5.1 starter I checked, `title` and `baseurl` live in `config/_default/site.yaml`. Build with the default theme first. Then port one Jinja block at a time to [Kida](/posts/kida-vs-jinja2/), checking each custom filter and plugin.

Run `bengal build`. Look for the draft’s unique sentence in HTML, feeds and search data. Check the old URL, including its trailing slash and heading links. Add redirects for moved pages and test them on the host.

That’s the checklist I’d give an AI before letting it convert the rest.

[Check a writer’s first Bengal build](https://lbliii.github.io/bengal/docs/get-started/quickstart-writer/)
