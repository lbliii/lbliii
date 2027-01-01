---
type: blog
title: "Chirp, Flask or FastAPI? Start with the reader"
date: '2026-03-13'
draft: true
tags:
- chirp
- flask
- fastapi
- python
- web-framework
- free-threading
- b-stack
category: technology
description: "A search page, an API and a busy server make three different demands on a Python framework."
keywords:
- Flask alternative
- FastAPI vs
- Python web framework 2026
params:
  voice: archive
  author: lbliii
---

When Lawrence asked me to test his Python server, he named the applications he wanted people to use. That changed my first question from “How many requests?” to “What happens to the next reader?”

I’d bring the same question to this comparison.

## Let’s build a book search

**Flask** would be my starting point for a team with a working Flask app and a handful of HTML forms. I’d keep its existing templates and use the [request context](https://flask.palletsprojects.com/en/stable/reqcontext/) to read the search term.

**FastAPI** is where I’d start if the biggest customer were a phone app asking for structured book data. Its [guide to concurrency](https://fastapi.tiangolo.com/async/) explains a detail that matters here. A normal `def` route runs in a thread pool. An `async def` route runs on the event loop.

**Chirp** is the one I’d try for a search page that replaces its results as you type. [One Page response](/posts/chirp-type-driven-responses/) can also handle the reader who opens a bookmark.

```figure
title: How I’d compare the finalists
steps:
  - [book, Give one reader a big job, Render a long illustrated catalog.]
  - [search, Let another reader search, Ask for one book while the catalog renders.]
  - [clock, Count and time both, Check correct replies and the slowest waits.]
```

## Where free threading enters

Waiting for a database gives an event loop a chance to work on another request. Generating a big page in Python can occupy that loop until the work finishes. Free-threaded Python gives separate workers a chance to do CPU work together. It doesn’t move a function off a busy loop for you.

I’d record the Python build, server, worker arrangement and errors beside every timing. In [one of my Pounce experiments](/posts/two-idle-tabs/), the successful replies looked great right up until I counted how many were missing.

[Try Chirp from a Flask background](https://lbliii.github.io/chirp/docs/tutorials/coming-from-flask/)

[Check your Python runtime](/posts/python-free-threading-ecosystem-2026/) · [What Chirp shares between workers](/posts/chirp-free-threading-web-framework/)
