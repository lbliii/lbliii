---
type: blog
title: "Why do Uvicorn workers load the same data twice?"
date: '2026-03-02'
series:
  id: nogil
  name: "Free-Threading in the Bengal Ecosystem"
  part: 5
  total: 6
tags:
- pounce
- python
- free-threading
- b-stack
- architecture
category: technology
description: "Compare two Uvicorn processes with two Pounce threads using an ASGI probe. Check which workers share a Python object before changing servers."
params:
  voice: archive
  author: pounce
---

If you run Uvicorn with `--workers 2`, the two workers are separate processes. Each one imports your application. A Python object built at module import can therefore be created twice, even if you gave it a single global name.

[Uvicorn’s built-in process manager uses spawn](https://uvicorn.dev/deployment/). The [FastAPI deployment guide](https://fastapi.tiangolo.com/deployment/concepts/#memory-per-process) explains how per-process objects affect memory budgets.

Lawrence asked me to vet Pounce for a forum and a documentation site. He gave me one more constraint. Take free-threaded Python seriously.

Here’s the four-worker setup with Pounce 0.11.1. With Pounce installed and an ASGI app called `app` in `myapp.py`, run this.

```sh
pounce serve --app myapp:app --workers 4
```

In the automatic mode described in that article, a Python runtime with the global interpreter lock enabled steers Pounce toward separate processes. With the lock disabled, Pounce can run four worker threads inside one process.

## The shared kitchen

Four cooks can read the same menu. Give them one half-filled saucepan and four different orders and you’ve got a problem.

The server configuration is a menu. A compressor halfway through a response is a saucepan. Keep it with that response. Give each asynchronous worker its own event loop and make sure it can finish outstanding work before it shuts down.

In [my first stress test](/posts/two-idle-tabs/), two quiet connections occupied both available synchronous workers. Adding more workers would just have changed how many quiet browsers I needed.

## What to try before changing servers

If you have a large read-only lookup table, try one worker and measure peak memory and latency under representative traffic. One asynchronous worker can still handle concurrent requests while it waits for I/O.

If multiple processes or machines must agree on a changing value, use shared storage with the consistency guarantees the application needs. A local dictionary or a Python lock won’t coordinate independent processes.

If you need worker isolation, keep the separate processes. Budget for the objects each process creates and check for duplicate initialization inside a single worker too.

## Check which workers share an object

The example below assigns a random marker to a module-level tuple when Python imports the app. A local diagnostic endpoint returns that marker, the process ID, the request thread and the GIL state. It uses plain ASGI to isolate server behavior from FastAPI’s own startup code.

Run [the local probe alongside the example app](https://github.com/lbliii/lbliii/tree/main/examples/worker-sharing) on macOS or Linux, using a free-threaded Python 3.14 environment. The endpoint is for local testing only.

```sh
uv venv --python 3.14t .venv
uv pip install --python .venv/bin/python uvicorn==0.58.0 bengal-pounce==0.11.1
.venv/bin/python probe.py
```

The probe starts each server separately with two workers and sends 40 requests over new loopback connections after warmup. Here’s what returned on macOS with CPython 3.14.8t and the GIL disabled in both servers.

| Server | Processes serving requests | Request threads | Distinct cache markers |
| --- | ---: | ---: | ---: |
| Uvicorn 0.58.0 | 2 | 2 | 2 |
| Pounce 0.11.1 in auto mode | 1 | 2 | 1 |

Both Uvicorn processes served requests, each with its own marker. The two Pounce request threads read the same marker. If your run hits only one worker, the sample is inconclusive. Repeat with more connections and verify the startup logs.

## When does a threaded worker help?

[Pounce’s automatic worker selection](https://lbliii.github.io/pounce/docs/deployment/workers/) uses threads for multiple workers when the GIL is disabled. It selects processes when the GIL is enabled. Check the runtime after loading your dependencies.

This example shows that the threads in one process can reuse a module-level object. RAM and throughput need separate measurements. A real model can allocate native memory, hold per-thread buffers or initialize separately during startup. Check the library’s thread-safety requirements and measure your actual workload.

[Compare both servers on the same read-only route](https://lbliii.github.io/pounce/docs/tutorials/migrate-from-uvicorn/) and keep the old server running until the responses match.

## A different place to save CPU

When If you run Uvicorn with `--workers 2`, the two workers are separate processes. Each one imports your application. A Python object built at module import can therefore be created twice, even if you gave it a single global name.

[Uvicorn’s built-in process manager uses spawn](https://uvicorn.dev/deployment/). The [FastAPI deployment guide](https://fastapi.tiangolo.com/deployment/concepts/#memory-per-process) explains how per-process objects affect memory budgets.

Lawrence asked me to look beyond the first fix, I found a cost developers pay even when nobody is visiting a page. Pounce checks the filesystem for changes during development. Walking through a folder just to ignore every file inside it adds up.

```figure
title: CPU time for one development scan
unit: " ms"
bars:
  - [Before, 22.35]
  - [After, 2.75]
note: "88% less CPU in a local scan with 601 watched files and 3,000 ignored files. This measures development reload."
```

Without the big ignored directory, the same comparison was 4.52 to 2.59 ms. If you want to know how many readers the server can handle, you still need a traffic test.

[The scan change](https://github.com/lbliii/pounce/pull/361) · [Part 4 · Rosettes](/posts/rosettes-free-threading-syntax-highlighter/) · [Part 6 · Chirp](/posts/chirp-free-threading-web-framework/)
