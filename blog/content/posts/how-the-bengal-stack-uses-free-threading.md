---
type: blog
title: "Two Python threads and one wrong browser tab"
date: '2026-12-20'
description: "Why does one request see another reader's page? Reproduce a Python race condition, fix it with ContextVar, and see how my stack separates shared config from per-request state."
tags: [python, free-threading, pounce, chirp, bengal]
category: technology
params:
  author: lbliii
---

Ada opens the installation guide and copies a command into her terminal. A minute later she goes looking for the next step. She has six tabs open. None of them say **Install**.

The guide is still there, right where she left it. The heading says **Install**. The tab says **Releases**.

That is the guide Ben just opened on another computer. How did his choice get into Ada's browser?

I built this mix-up on purpose. It started with a question about [Pounce](https://github.com/lbliii/pounce), my Python web server. If I loaded a catalog of guides into memory, would I need a copy for every worker?

[In my experiment](/posts/pounce-free-threading-asgi-server/), I gave a stand-in for the catalog a random label when the app loaded. With the global interpreter lock (GIL) disabled, Pounce chose threads for its two workers in automatic mode. Both workers reported the same label. On free-threaded Python they could read the same catalog in parallel.

Then I wondered how little it would take to get the two readers mixed up. It took one more shared variable.

## When did the title change?

In my example, each thread builds a page in two passes. First it looks up the heading using the address the reader asked for. It saves the page name in a variable called `shared_page` so the renderer can look up the browser title later.

Think of that variable as a bookmark in the catalog. I pause Ada's thread just after it puts the bookmark at *Install*. Then I let Ben open his guide.

```figure
title: How Ben’s title ends up in Ada’s tab
diagram: shared-bookmark
note: Follow the bookmark down the middle. Ben moves it before Ada’s thread looks up the title.
```

Ada's thread comes back to finish the page. It reads the bookmark and gets *Releases*. The heading was already written, so it still says *Install*.

Here is the part that makes this race condition easy to miss. **Every lookup returned the right answer.** Ada's second lookup asked the wrong question. It asked which guide anyone had opened most recently.

A lock around each read and write would allow exactly the sequence in the diagram. Turning the GIL back on wouldn't help either. The second thread can still run between the two lookups.

## Whose bookmark is it?

In a small renderer I would pass the page name straight to the title helper. When the helper lives inside a layout several calls away, Python's [`ContextVar`](https://docs.python.org/3/library/contextvars.html) lets it look up a value in the current execution context. Each request runs in its own thread, calls the same helper, and sees the page name it set.

```python
import contextvars as ctx

current_page = ctx.ContextVar(
    "current_page"
)

def browser_title():
    slug = current_page.get()
    return CATALOG[slug]
```

I set the bookmark when the request starts. Python hands back a token that remembers what was there before. Even if rendering fails, I put things back before the worker takes another request.

```python
token = current_page.set(slug)
try:
    title = browser_title()
finally:
    current_page.reset(token)
```

## Let Ben interrupt again

[Download the standalone example](https://github.com/lbliii/lbliii/blob/main/examples/worker-sharing/two_readers.py) and run it with Python 3.11 or newer. It uses only the standard library, and you can leave the GIL on.

The script runs the same interruption twice. In both runs Ben opens *Releases* between Ada's two lookups. Watch the last word on Ada's line.

```text
One shared selection
     Heading   Tab
Ada  Install   Releases
Ben  Releases  Releases

One selection per request
     Heading   Tab
Ada  Install   Install
Ben  Releases  Releases
```

```figure
title: One catalog, two bookmarks
diagram: separate-bookmarks
note: Both requests read the same catalog. Each title now matches the heading beneath it.
```

## One rule across the whole stack

Deciding what is shared and what belongs to one request up front is much cheaper than hunting down a mutable global after traffic arrives. I follow the same boundary across every library in my stack:

- **Freeze shared configuration at startup.** [Chirp](https://github.com/lbliii/chirp) freezes its route table and app configuration before the first request arrives, and [Kida](https://github.com/lbliii/kida) compiles templates into immutable objects that worker threads share without copying. If a caller needs different template settings, Kida copies the configuration into a new environment instead of mutating the shared one.
- **Scope request state to the life of the response.** Anything tied to one reader stays inside that request or in a `ContextVar`. In Chirp, the Content Security Policy nonce middleware gives each response a one-time code that both the response header and inline script tags need. When a response streams out in pieces, the streaming sender sets that nonce again while chunks are written and resets it afterward so the bookmark lasts until the final byte.
- **Isolate parallel build tracking.** During static builds with effect tracing enabled, Bengal's render recorder uses a `ContextVar` to track which page is reading a data file, so an edit to that file maps back to the right page even when other pages are rendering concurrently.

Whenever I see a variable called `current_page`, I ask *current for whom, and for how long?* The catalog can stay in memory all day. Ada's bookmark lasts only until her page is finished.
