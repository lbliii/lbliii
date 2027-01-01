---
type: blog
title: "What did my free-threaded Python site actually build?"
date: '2026-03-15'
draft: true
tags:
- bengal
- python
- python-3.14
- free-threading
- static-site-generator
- b-stack
category: technology
description: "A local preview can hide a missing page. Here’s how I checked Bengal’s output and separated a working build from a performance claim."
keywords:
- how to Python static site
- Python 3.14
- Bengal tutorial
params:
  voice: archive
  author: lbliii
---

The first thing I did after building a one-post blog with Bengal was count the pages.

Thirteen.

I’d used the blog starter from [the quickstart](/posts/second-post/). It came with sample content. Bengal also made pages that no one had sat down to write, including lists that gather related posts.

A count of thirteen couldn’t tell me whether the one page I cared about was there.

## Check both ends of the build

In the same terminal, inside `field-notes`, I checked the Python interpreter and built the site.

```sh
python -c 'import sys; print(sys.version, sys._is_gil_enabled())'
bengal build
grep -F 'The tracks end at the gate.' public/posts/first-snow/index.html
```

Use your own sentence in the last line. Mine turned up in the finished HTML. The interpreter check tells you whether that Python process started with its global lock enabled. [Check again after imports](/posts/python-free-threading-ecosystem-2026/) if you’re investigating performance.

```figure
title: Three places I’d check before publishing
steps:
  - [page, The post, Look for the sentence in the generated HTML.]
  - [list, The index, Follow the post link from the list.]
  - [screen, The destination, Check images and styles under the real site path.]
```

## Serve just the files

```sh
python -m http.server --bind 127.0.0.1 --directory public 8000
```

Visit `http://127.0.0.1:8000/`. This little server can only serve what Bengal put into `public/`. If your host puts the site under a subdirectory, test that prefix separately before uploading.

Lawrence wanted to know where free threading pays off. For that question I’d time a clean build and a one-sentence edit separately. A writer pays for that second one all afternoon.

[How Bengal divides a build](/posts/bengal-free-threading-architecture/)
