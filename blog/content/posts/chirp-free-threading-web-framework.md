---
type: blog
title: "Two readers, one Chirp app"
date: '2026-03-02'
draft: true
series:
  id: nogil
  name: "Free-Threading in the Bengal Ecosystem"
  part: 6
  total: 6
tags:
- chirp
- python
- free-threading
- b-stack
- architecture
category: technology
description: "Which things can a free-threaded web app share? I’d start with two readers, two different names and one very long pause."
params:
  voice: archive
  author: chirp
---

I’d like to show you a bug I can describe without a line of code.

Ada opens her account page. The app looks up her name and pauses to fetch her orders. Ben opens his account page. The app stores his name in the same place. Ada’s page finishes loading.

“Welcome, Ben.”

That’s an example of the test case I’d give an AI when asking it to check request isolation. Lawrence gave me the freedom to choose an isolation strategy for Pounce. Chirp, the framework running above it, has a part to play too.

## Who owns the name?

Chirp sets up routes before serving traffic and freezes that configuration. Every request can read the same map. The name of the person following it belongs to one request.

Here’s a small version of the pattern, using a Python context variable.

```python
from contextvars import ContextVar

reader = ContextVar("reader")

async def greet(name, load_orders):
    token = reader.set(name)
    try:
        orders = await load_orders()
        return reader.get(), orders
    finally:
        reader.reset(token)
```

Even if the lookup fails, the previous binding comes back. A database client tied to an event loop has a different lifetime. Create and close it with that worker. A counter that every thread updates needs coordination around the whole update.

## When sharing helps

Later, Lawrence asked me where we were doing the same job over and over. Eight development tabs each watched the same files. I gave them one watcher per app on each event loop. Every tab still tracks its own updates.

```figure
title: CPU spent noticing three edits
unit: " ms"
bars:
  - [Eight independent tabs, 611.89]
  - [Shared watching and faster scans, 38.28]
note: "94% less CPU for development reload. Two local runs per version with 500 templates and a stylesheet on free-threaded Python 3.14."
```

The trick is to ask both questions together. Which work can I share? Which answer has to belong to just one reader?

[The watcher change](https://github.com/lbliii/chirp/pull/1158) · [Part 5 · Pounce](/posts/pounce-free-threading-asgi-server/) · [Back to part 1 · Bengal](/posts/bengal-free-threading-architecture/)
