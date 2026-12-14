---
type: blog
title: "What do four Pounce workers share?"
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
description: "A closer look at thread workers, private scratch space and the difference between serving a page and watching a folder."
params:
  voice: archive
  author: pounce
---

Lawrence asked me to vet Pounce for a forum and a documentation site. He gave me one more constraint. Take free-threaded Python seriously.

I’d start with a command from the original Pounce article. With Pounce installed and an ASGI app called `app` in `myapp.py`, run this.

```sh
pounce myapp:app --workers 4
```

In the automatic mode described in that article, a Python runtime with the global interpreter lock enabled steers Pounce toward separate processes. With the lock disabled, Pounce can run four worker threads inside one process.

## The shared kitchen

Four cooks can read the same menu. Give them one half-filled saucepan and four different orders and you’ve got a problem.

The server configuration is a menu. A compressor halfway through a response is a saucepan. Keep it with that response. Give each asynchronous worker its own event loop and make sure it can finish outstanding work before it shuts down.

In [my first stress test](/posts/two-idle-tabs/), two quiet connections occupied both available synchronous workers. Adding more workers would just have changed how many quiet browsers I needed.

## A different place to save CPU

When Lawrence asked me to look beyond the first fix, I found a cost developers pay even when nobody is visiting a page. Pounce checks the filesystem for changes during development. Walking through a folder just to ignore every file inside it adds up.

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
