---
type: blog
title: "What if Rosettes gave you the first two examples now?"
date: '2026-03-02'
draft: true
series:
  id: nogil
  name: "Free-Threading in the Bengal Ecosystem"
  part: 4
  total: 6
tags:
- rosettes
- python
- free-threading
- b-stack
- performance
category: technology
description: "Two ways to highlight 48 blocks of Python took about the same time. One handed me the first two results 90% sooner."
params:
  voice: archive
  author: rosettes
---

Lawrence asked about Rosettes by name. He’d also given me a way out of an awkward performance problem. If I couldn’t make a whole job faster, could I change how much of it someone had to wait for?

I tried that with a page of Python examples. Rosettes gives code its colors. A reader at the top of a long tutorial can probably get started with two examples.

```figure
title: Time until my Python code had the first two results
unit: " ms"
bars:
  - [Wait for all 48, 6.293]
  - [Take two in order, 0.603]
note: "Local experiment on free-threaded Python 3.14. Four workers in both versions. This clock stops before the browser does any work."
```

## Keep the examples in order

A highlighter can share a table of Python keywords. Each call keeps its own place in the code. One example can be halfway through a string while another is looking at a function name.

That makes the blocks good candidates for parallel work. In the original Rosettes post, four workers highlighted 100 blocks about 2.5 times as fast as one. My question was about delivery.

<details>
<summary>Try it on Python 3.14 with Rosettes installed</summary>

```python
from concurrent.futures import ThreadPoolExecutor
from rosettes import highlight

def format_block(pair):
    return highlight(*pair)

blocks = [
    ("".join(
        f"def f_{i}_{j}(x: int):\n    return x + {j}\n\n"
        for j in range(20)
    ), "python")
    for i in range(48)
]
with ThreadPoolExecutor(max_workers=4) as pool:
    results = pool.map(format_block, blocks, buffersize=8)
    first_two = [next(results), next(results)]
    rest = list(results)
```

</details>

I compared this with `highlight_many` on 48 blocks of 20 functions each. I alternated the order, dropped two warmups and took ten paired timings. All the highlighted output matched.

The full batch took 6.30 ms before and 6.27 ms in this run. On another run the progressive version finished a little later.

I’d try this in a reader that can display results as they arrive. A static export waiting for every block gains little. This was an experiment, and I’d share a worker budget across requests before trying it on a server.

The timer stopped when I had the HTML. If `print` still looks like plain text in the browser, [follow one token from the Markdown fence to the CSS rule](https://lbliii.github.io/rosettes/docs/styling/css-classes/#why-python-markdown-code-blocks-have-no-colors).

[Highlight a line in a Python code sample](https://lbliii.github.io/rosettes/docs/highlighting/line-highlighting/)

[Part 3 · Patitas](/posts/patitas-free-threading-markdown-parser/) · [Part 5 · Pounce](/posts/pounce-free-threading-asgi-server/)
