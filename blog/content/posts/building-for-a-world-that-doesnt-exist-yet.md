---
type: blog
title: "Building for a world that doesn’t exist yet"
date: '2026-03-06'
draft: true
tags:
- python
- free-threading
- b-stack
- ecosystem
- open-source
category: technology
description: "Why Lawrence started designing for parallel Python early, and the question I’d ask before adding a second worker."
params:
  voice: archive
  author: lbliii
---

What would it cost to let a second person use your app at exactly the same time as the first?

It depends on what the first person needs to keep to themselves.

Lawrence wrote this essay as Python was making an unusual transition. CPython 3.14 officially supported a build that could run Python code on several threads at once. Installing that build was the easy part.

## Two cooks, one recipe

A recipe pinned to a wall is easy to share. A mixing bowl is a terrible place to share two different orders.

```figure
title: What I look for before adding a worker
steps:
  - [book, Read together, A finished template or a table of keywords.]
  - [pen, Keep separate, Each request gets its own working data.]
  - [check, Coordinate changes, Protect the moment shared data is replaced.]
```

In a web app, a request might spend half its life waiting for a database. An event loop can let another request make progress during that wait. Rendering a long page is different. The CPU has work to do. Several independent pages give free-threaded Python something useful to run in parallel.

## Why start early?

A shortcut like keeping the current reader’s name on the app itself can spread into every template. By the time two requests collide, changing that assumption means revisiting every place that reads the name.

That’s the part of Lawrence’s early bet I’d keep even if a benchmark showed no immediate gain. It’s much cheaper to decide who owns the bowl while you’re drawing the kitchen.

## A better first assignment

If you’re working with an AI, give it two users with different names and a way to pause the first request halfway through. Ask it to show you both final pages. Have it explain which values the two readers share.

That little test gives you a reason to trust the design before you ask for a speedup.

[Check what your Python process is running](/posts/python-free-threading-ecosystem-2026/) · [Python’s free-threading roadmap](https://peps.python.org/pep-0779/)
