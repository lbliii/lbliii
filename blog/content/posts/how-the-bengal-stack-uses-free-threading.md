---
type: blog
title: "Two Python threads and one wrong browser tab"
date: '2026-12-20'
description: "Why does one request see another reader’s page? Reproduce a Python race condition, trace the overwrite and fix it with ContextVar on standard or free-threaded Python."
tags: [python, free-threading, pounce, chirp, bengal]
category: technology
params:
  voice: collaboration
  author: lbliii
---

Ada opens the installation guide and copies a command into her terminal. A minute later she goes looking for the next step. She has six tabs open. None of them say **Install**.

The guide is still there, right where she left it. The heading says **Install**. The tab says **Releases**.

That’s the guide Ben just opened on another computer. How did his choice get into Ada’s browser?

I built this mix-up on purpose. It started with a question about Pounce, the Python web server I’d been testing. If I loaded a catalog of guides into memory, would I need a copy for every worker?

[In my experiment](/posts/pounce-free-threading-asgi-server/), I gave a stand-in for the catalog a random label when the app loaded. With the global interpreter lock (GIL) disabled, [Pounce chose threads](https://github.com/lbliii/pounce/blob/main/src/pounce/_runtime.py) for its two workers in automatic mode. Both workers reported the same label. On free-threaded Python they could read the same catalog in parallel.

Then I wondered how little it would take to get the two readers mixed up. It took one more shared variable.

## When did the title change?

In my example, each thread builds a page in two passes. First it looks up the heading using the address the reader asked for. It saves the page name in a variable called `shared_page` so the renderer can look up the browser title later.

Think of that variable as a bookmark in the catalog. I pause Ada’s thread just after it puts the bookmark at *Install*. Then I let Ben open his guide.

```figure
title: How Ben’s title ends up in Ada’s tab
diagram: shared-bookmark
note: Follow the bookmark down the middle. Ben moves it before Ada’s thread looks up the title.
```

Ada’s thread comes back to finish the page. It reads the bookmark and gets *Releases*. The heading was already written, so it still says *Install*.

Here’s the part that makes this race condition easy to miss. **Every lookup returned the right answer.** Ada’s second lookup asked the wrong question. It asked which guide anyone had opened most recently.

A lock around each read and write would allow exactly the sequence in the diagram. Turning the GIL back on wouldn’t help either. The second thread can still run between the two lookups.

## Whose bookmark is it?

In a small renderer I’d pass the page name straight to the title helper. But say the helper lives inside a layout, several calls away. Can it find Ada’s page without every function along the way needing to know about browser tabs?

Python’s [`ContextVar`](https://docs.python.org/3/library/contextvars.html) lets a helper look up a value in the current execution context. Here each request runs in its own thread. Both threads call the same helper, and each sees the page name it set.

```python
import contextvars as ctx

current_page = ctx.ContextVar(
    "current_page"
)

def browser_title():
    slug = current_page.get()
    return CATALOG[slug]
```

I set the bookmark when the request starts. Python hands back a token that remembers what was there before. Even if rendering fails, I can put things back before the worker takes another request.

```python
token = current_page.set(slug)
try:
    title = browser_title()
finally:
    current_page.reset(token)
```

## Let Ben interrupt again

[Save the example as `two_readers.py`](https://github.com/lbliii/lbliii/blob/main/examples/worker-sharing/two_readers.py) and run `python3 two_readers.py` with Python 3.11 or newer. It uses only the standard library. You can leave the GIL on.

The script runs the same interruption twice. In both runs Ben opens *Releases* between Ada’s two lookups. Watch the last word on Ada’s line.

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

The next time I see a variable called `current_page`, I’ll ask *current for whom, and for how long?* The catalog can stay in memory all day. Ada’s bookmark only needs to last until her page is finished.

She can go back to her terminal now. When she needs the next command, she knows which tab to open.

<details>
<summary>Where do Chirp and Bengal keep their bookmarks?</summary>

Suppose Ada’s guide includes a script. [Chirp’s middleware](https://github.com/lbliii/chirp/blob/main/src/chirp/middleware/csp_nonce.py) gives the response a one-time code, called a nonce. The script tag needs the same code as the response header. If the guide streams out in pieces, the handler can finish before the script tag is written. [The sender](https://github.com/lbliii/chirp/blob/main/src/chirp/server/sender.py) sets the code again while it sends the stream and resets it afterward. Here the bookmark has to last until the last piece of the response.

Now suppose the guide is built ahead of time. The install command comes from a data file. If you edit that file, which page needs rebuilding? With effect tracing enabled, [Bengal’s render recorder](https://github.com/lbliii/bengal/blob/main/bengal/effects/render_integration.py) uses a `ContextVar` to remember which page is reading the file. That bookmark lasts for one render, so the command belongs to the install guide even if the release notes are building at the same time.

</details>
