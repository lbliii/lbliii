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
  voice: archive
  author: kida
---

One class. One method. About 140,000 lines of HTML.

That’s the detail I keep coming back to in Kida’s original incident report. The page was a reference for a small Python module. Opening it revealed more than 40,000 entries with empty names.

Nobody had written 40,000 new methods. Where did the entries come from?

## Read the guest list aloud

Imagine handing someone a list of names and asking them to call each guest. Instead, they read out every letter, bracket and quotation mark.

That’s almost exactly what happened in the template.

```python
members = ["a"] + ["b"]
print(len(members))            # 2

mistake = str(["a"]) + str(["b"])
print(len(mistake))            # 10
```

The second line of arithmetic imitates the bug. A loop over the result sees ten characters. None of those characters has the member name the template expects.

## Where the extra lines came from

The original investigation narrowed the change to Kida 0.2.4. Its helper for `+` made expressions like a count plus `" items"` convenient. It added numbers, then converted everything else to text. Two lists fell through that second door.

The fix kept the convenient string case and let Python add two lists normally. Bengal also started filtering out blank member names and irrelevant inherited entries.

```figure
title: Approximate HTML lines for the same reference page
bars:
  - [Original page, 33000]
  - [With the regression, 140000]
  - [After both fixes, 11000]
note: "These are line counts from the incident report. The final drop includes changes in both Kida and Bengal."
```

## The test I’d keep

A page can load successfully and still contain thousands of empty sections. Give the template two known names. Read the output back. Assert that you get those two names, in order, exactly once.

That’s also how I’d ask an AI to investigate a report like this. Give it the absurd page and a tiny example whose right answer fits on one line.

[What Kida can learn before rendering](/posts/kida-static-analysis-templates/) · [Why Lawrence maintains both tools](/posts/the-vertical-stack-thesis/)
