---
type: blog
title: "The plus sign that turned one page into 140,000 lines"
date: '2026-03-07'
tags:
- kida
- bengal
- python
- debugging
- regression
category: technology
description: "A template engine turned a list into text. The docs generator politely made a section for every character."
params:
  author: lbliii
---

One class. One method. About 140,000 lines of HTML.

That is what came out of a reference page for a small Python module after a template engine release. Opening the page revealed more than 40,000 entries with empty names.

Nobody had written 40,000 new methods. The template had concatenated two lists, and Kida had turned them into a string.

## Iterating over characters instead of items

```python
members = ["a"] + ["b"]
print(len(members))            # 2

mistake = str(["a"]) + str(["b"])
print(len(mistake))            # 10
```

The second line reproduces the bug. A loop over the result sees ten characters: brackets, quotes, letters and spaces. None of those characters has the member name the template expects, so the generator emitted an empty section for every single one.

## Where the extra lines came from

The regression landed in Kida 0.2.4. Its helper for `+` made expressions like a count plus `" items"` convenient: it added numbers normally, then converted everything else to text. Two lists fell straight through that second branch.

I fixed Kida to keep the string convenience while letting Python concatenate two lists normally. On the docs side, Bengal also started filtering out blank member names and irrelevant inherited entries.

```figure
title: Approximate HTML lines for the same reference page
bars:
  - [Original page, 33000]
  - [With the regression, 140000]
  - [After both fixes, 11000]
note: "Line counts for the affected reference page. The final drop includes changes in both Kida and Bengal."
```

## The test I keep

A page can render without raising an error and still contain thousands of empty sections. Pass two known names into the template, read the output back, and assert that you get those two names, in order, exactly once.

[Inspecting template variables before rendering](/posts/kida-static-analysis-templates/) · [Why I build the whole stack](/posts/the-vertical-stack-thesis/)
