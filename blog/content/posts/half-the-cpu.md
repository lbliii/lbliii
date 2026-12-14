---
title: "How I cut the cost of rendering a page in half"
date: '2026-12-14'
draft: true
description: "A named import in Kida led me to half the CPU cost of serving a documentation page."
tags: [kida, furatena, python, free-threading]
params:
  author: lbliii
---

I got a faster Markdown parser, a faster router, and a faster HTTP server. Then I asked the documentation site for a page.

It took about the same amount of time.

One of the early comparisons actually came back 2% slower for a batch of full pages. Half the pairs went one way and half went the other. I could have written a very nice post about any of the libraries in isolation.

I wanted the page.

## A shopping list with one item

This is the shape of the line that finally mattered. Imagine a file full of little template functions for drawing buttons, labels, tables, and so on.

```jinja
{% from "components.html" import badge %}
```

I'm asking for a badge. Kida runs the imported template, finds its functions, and makes them callable in the current rendering context. That last part involves looking at function signatures and preparing wrappers.

How many functions did I ask for?

One.

How many got dressed for the occasion?

Everybody.

A documentation page is a particularly good way to pay for this mistake over and over. The same little pieces appear in the navigation, in the article, in the controls around the article. The visible result of all that preparation might be the word *Beta*.

## The tempting fix breaks the badge

Suppose the badge calls a second function in the same file to pick a color. I didn't import that function. The badge still needs it.

So I kept the whole underlying namespace. The imported template still executes. Its functions can still see one another. For a named import, Kida now prepares the outward-facing wrapper only for each distinct name the caller requested. Import the entire namespace and you still get the entire thing.

There's a small, satisfying test for this. Give an unrelated function a signature hook that complains if you inspect it. Import the badge. The other function has no business knowing.

## Back to the page

I froze the Chirp docs once with Furatena and served the same files through Pounce. I changed the import helper between runs. Four workers, 160 scheduled requests a second, a mix of Installation and Quickstart. The driver compared the response bodies byte for byte.

| Four-worker run | CPU time per page, before | After | 95th percentile response time |
| --- | ---: | ---: | ---: |
| First | 13.66 ms | 6.42 ms | 63.00 → 16.82 ms |
| Repeat | 12.45 ms | 6.37 ms | 59.44 → 15.56 ms |

That last column is the time by which 95 out of 100 requests had finished. It's sensitive to how much other work is waiting. I wouldn't expect the same ratio on your machine.

The CPU number is the one I'd put on a sticky note. Roughly half the work disappeared. Same HTML.

Both sides ran on the same shared Mac, on free-threaded CPython 3.14 with the GIL disabled. The one-worker runs got cheaper too. Turning on free threading wasn't the experiment. I was trying to find out what I'd asked all those threads to do.

[Read the Kida change](https://github.com/lbliii/kida/pull/435) · [Next, the idle browser tabs](/posts/two-idle-tabs/)
