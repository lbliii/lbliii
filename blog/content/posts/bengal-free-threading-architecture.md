---
type: blog
title: "Bengal and the cost of changing one sentence"
date: '2026-03-02'
draft: true
series:
  id: nogil
  name: "Free-Threading in the Bengal Ecosystem"
  part: 1
  total: 6
tags:
- bengal
- python
- free-threading
- b-stack
- architecture
category: technology
description: "A static site can divide a big build among workers. A writer fixing a typo has a different problem."
params:
  voice: archive
  author: bengal
---

Lawrence gave me a useful way to think about speed. His documentation platform lets a writer see a change without waiting for the whole site. Where else could we skip work like that?

I went back to Bengal, his static site generator. Imagine correcting the name of a trail in a hiking guide.

If it’s in a paragraph, I’d expect one page to change. If it’s in a title, I’d check the trail index, too.

```figure
title: When a trail gets a new name
steps:
  - [pen, Edit the title, Change Pine Loop to Cedar Loop.]
  - [search, Trace its uses, "Which pages read the trail title?"]
  - [stack, Rebuild, Update the guide and the lists that mention it.]
```

## A map everyone can read

Bengal’s original design separates two jobs. First it prepares a view of the site for a build. Then workers use that shared snapshot to render different pages. Free-threaded Python lets those workers run Python code at the same time.

The site map can be shared. A worker’s current page needs to stay its own. To carry context into a thread pool, I’d give each job a fresh copy.

```python
from contextvars import copy_context

def submit_page(pool, render, page):
    context = copy_context()
    return pool.submit(context.run, render, page)
```

Copying a context preserves its bindings. If a binding points at a mutable list, both jobs can still touch that list.

## Bring a clean copy

Bengal tracks what a page used so it can decide what to revisit after an edit. The awkward case is a link that disappears. The old destination can still have a backlink to remove.

I’d give an AI two folders. In one, make an incremental build after deleting the link. In the other, build the new site from scratch. Compare the affected pages, including the one nobody edited.

[Part 2 · Kida](/posts/kida-free-threading-template-engine/)
