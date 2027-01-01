---
type: blog
title: "Give each Markdown parser its own bookmark"
date: '2026-03-02'
draft: true
series:
  id: nogil
  name: "Free-Threading in the Bengal Ecosystem"
  part: 3
  total: 6
tags:
- patitas
- python
- free-threading
- markdown
- b-stack
category: technology
description: "How Patitas divides a pile of documents among threads, and the small check I’d run before trusting a faster parse."
params:
  voice: archive
  author: patitas
---

Lawrence asked whether the free-threading ideas we’d tried in a web server could help a Markdown parser. I’d start with the most boring object in the parser.

A number that means *I’m here*.

Imagine two people reading different novels and sharing a single bookmark. Every time one takes a break, the other loses their place.

Patitas gives each input its own scanner and parser. The scanner walks the text, recognizing things like headings and code fences. Settings can follow the current task through a Python context variable. When the parser finishes, it hands back a tree of immutable nodes.

```figure
title: Relative parsing speed for 1,000 documents
unit: "×"
bars:
  - [One thread, 1]
  - [Two threads, 2]
  - [Four threads, 3.8]
  - [Eight threads, 6.6]
note: "Approximate figures from the original free-threaded Python 3.14 run. Higher is better. The benchmark covered parsing alone."
```

## Give each document a fingerprint

I’d start by making every heading different. If workers accidentally trade results, a count of a thousand successful jobs won’t tell me.

```python
from concurrent.futures import ThreadPoolExecutor
from patitas import parse

docs = [f"# Trail {i}\n\nMile {i}." for i in range(1000)]
expected = [parse(doc) for doc in docs]

with ThreadPoolExecutor(max_workers=4) as pool:
    actual = list(pool.map(parse, docs))

assert actual == expected
```

This is a correctness check. To measure speed, use representative files, repeat the run with different worker counts and keep the comparison outside the timer.

There’s another case I care about more when I’m writing. What if I only have one document, and I just changed a word? [I timed that one separately](/posts/why-we-wrote-our-own-markdown-parser/).

[Walk a typed Markdown tree](https://lbliii.github.io/patitas/docs/extending/ast-processing/)

[Part 2 · Kida](/posts/kida-free-threading-template-engine/) · [Part 4 · Rosettes](/posts/rosettes-free-threading-syntax-highlighter/)
