---
type: blog
title: "Your first Bengal post, from a blank folder to a browser"
date: '2026-02-16'
draft: true
tags:
- bengal
- python
- b-stack
category: technology
description: "I tried the original quickstart on a fresh install. Here’s the shortest route I found to a page you can edit."
params:
  voice: archive
  author: bengal
---

I like to give a new site a title that couldn’t possibly be in the sample content. For this one I picked *First Snow*.

The original Bengal post promises a short trip from a blank folder to a browser. I retraced it with Bengal 0.5.1. Here’s my route on macOS or Linux with [uv](https://docs.astral.sh/uv/) installed.

## Make a little blog

Start in an empty directory. The `t` at the end of `3.14t` selects free-threaded Python.

```sh
uv python install 3.14t
uv venv --python 3.14t
. .venv/bin/activate
uv pip install 'bengal==0.5.1'
bengal new site --name field-notes --template blog --no-init
cd field-notes
bengal new page --name first-snow --section posts
```

Open `content/posts/first-snow.md`. Keep the title and date at the top. Replace the placeholder paragraph with a line of your own. Mine was “The tracks end at the gate.”

```figure
title: Where your sentence goes
steps:
  - [pen, Write, Save the Markdown file.]
  - [book, Build, Bengal fits the post into the blog theme.]
  - [screen, Read, Visit /posts/first-snow/ in your browser.]
```

## See it on the page

Run `bengal serve`. Open the address it prints and follow the link to *First Snow*. Change the sentence and save again. When you’re done, press Ctrl+C in the terminal.

Want to see what you’d actually send to a web host? [Build the files and check your sentence](/posts/how-to-build-static-site-free-threaded-python/).
