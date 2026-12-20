---
type: blog
title: "How the Bengal stack uses free-threaded Python"
date: '2026-12-20'
description: "Trace a shared lookup table through Pounce, isolate request state in Chirp and keep page dependencies separate in a parallel Bengal build."
tags: [python, free-threading, pounce, chirp, bengal]
category: technology
params:
  voice: collaboration
  author: lbliii
---

I wanted to know whether two Python workers were reading the same object. So I gave the object a random name, asked for it 40 times and wrote down which thread answered each request.

I got two names from Uvicorn and one from Pounce. That’s a useful result for a big read-only table. It would be a terrible result for two readers’ private drafts.

## Check the running interpreter

A free-threaded build of CPython can still run with the global interpreter lock enabled. I run this check in the application process after importing its dependencies.

```python
import sys
import sysconfig

print("Built for free threading:", bool(sysconfig.get_config_var("Py_GIL_DISABLED")))
print("GIL enabled now:", sys._is_gil_enabled())
```

On CPython 3.14t I looked for `True` and then `False`. If the second answer changes during startup, [check the imports one at a time](/posts/python-free-threading-ecosystem-2026/). A package with a native extension can change the result.

## Pounce shares the table

[The probe](https://github.com/lbliii/lbliii/tree/main/examples/worker-sharing) builds a tuple when the ASGI module loads. From the example directory on macOS or Linux, run it in a fresh environment.

```sh
uv venv --python 3.14t .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python probe.py
```

On my Mac with CPython 3.14.8t, Uvicorn 0.58.0 served requests from two process IDs. Each had its own marker. With Pounce 0.11.1, two request threads reported the same process ID and marker. Both servers had the GIL disabled.

Read [Pounce’s worker selection](https://github.com/lbliii/pounce/blob/main/src/pounce/_runtime.py) starting at `detect_worker_mode()`. With multiple workers in auto mode, the GIL check determines whether workers share a process. In the threaded case, each worker can read the same immutable tuple. If only one worker answers in your run, you need another sample.

The marker tells me how often the module created this object in the workers I reached. To compare memory use or latency I’d need [a different test with the real app](/posts/pounce-free-threading-asgi-server/).

## Chirp keeps a value with a request

Now try sharing the last page a reader opened. Imagine one request stores its page in a module variable and waits for a database query. A second request writes a different page before the first resumes. A lock around each individual assignment still lets the first reader see the second page. This can happen on a single async thread too.

Pass the page as an argument when you can. For state that has to reach several layers, look at [Chirp’s nonce middleware](https://github.com/lbliii/chirp/blob/main/src/chirp/middleware/csp_nonce.py). It binds a value to a `ContextVar`, saves the token and resets it in a `finally` block. Here’s the same pattern with a page name.

```python
from contextvars import ContextVar

current_page = ContextVar("current_page")

async def render(name, renderer):
    token = current_page.set(name)
    try:
        return await renderer()
    finally:
        current_page.reset(token)
```

Binding a mutable dictionary in two contexts still leaves both looking at the same dictionary. I’d test this helper with two overlapping renders and a third that raises, then check that the caller’s original binding survived.

## Bengal keeps a record for each page

Suppose I render a home page and a changelog in parallel. Only the home page reads the list of recent posts. If both renders append to a single list of dependencies, I lose the information I need to skip the changelog on the next edit.

[Bengal’s render integration](https://github.com/lbliii/bengal/blob/main/bengal/effects/render_integration.py) binds the current effect context while it records the work for a render. Follow `_current_effect_context` through `set` and `reset`. The build can collect the results and still tell which render used which input.

For a concrete test, change the title of a recent post. Check that the home page shows the new title and that the unrelated changelog stays out of the rebuild. Then compare the output with a clean build. Skipping the wrong page can make a very fast build look convincing.
