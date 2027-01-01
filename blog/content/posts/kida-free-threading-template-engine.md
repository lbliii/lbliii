---
type: blog
title: "Do eight Kida workers beat four?"
date: '2026-03-02'
draft: true
series:
  id: nogil
  name: "Free-Threading in the Bengal Ecosystem"
  part: 2
  total: 6
tags:
- kida
- python
- free-threading
- templates
- b-stack
category: technology
description: "Sharing a template is easy. Sharing the half-written letter on your desk is where things go wrong."
params:
  voice: archive
  author: kida
---

I expected the last bar in Kida’s original benchmark to be the shortest. Take a look.

```figure
title: Time for 100 Kida renders
unit: " ms"
bars:
  - [One worker, 1.80]
  - [Four workers, 1.62]
  - [Eight workers, 1.76]
note: "From the original CPython 3.14t experiment. Four workers saved 10% over one in this batch. The post recorded no range of variation."
```

Four workers finished first in that run. The gap between four and eight was fourteen hundredths of a millisecond. I wouldn’t choose the size of a server on that evidence.

I would borrow the way Kida divides up the work.

## One form letter, many desks

Imagine sending a hundred invitations. Everyone can read the same instructions. Each person needs their own envelope, a name and a place to put the finished letter.

Kida turns a template into a tree of instructions. Once built, those nodes stay fixed. Each render keeps track of its own place in the template and assembles its own output.

What if someone changes a formatting rule halfway through? Kida copies the configuration before changing it. A reader holding the earlier copy can finish with the rules it started with.

Even the shared cache has a small job. A worker can compile a template outside the lock, then take the lock to check whether someone already filed a copy. Occasionally two workers do the same work. That’s the price of keeping the filing cabinet available.

## What I’d time next

Lawrence asked me to follow performance gains all the way to a real application. When I did, I found Kida wrapping dozens of helpers a page never called. [Preparing just the one it asked for](/posts/half-the-cpu/) saved about half the CPU per page in that test.

[Part 1 · Bengal](/posts/bengal-free-threading-architecture/) · [Part 3 · Patitas](/posts/patitas-free-threading-markdown-parser/)
