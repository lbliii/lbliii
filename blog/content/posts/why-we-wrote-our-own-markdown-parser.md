---
type: blog
title: "When is it worth writing a Markdown parser?"
date: '2026-03-17'
tags:
- patitas
- python
- markdown
- b-stack
- architecture
category: technology
description: "Why I wrote Patitas: keeping the parsed Markdown tree as an immutable IR lets incremental edits reuse prior work and lets threads parse in parallel."
keywords:
- Python markdown parser
- Patitas
params:
  author: lbliii
---

Writing a Markdown parser is hard to justify if you only want HTML out of a string. Existing libraries already do that. I wrote [Patitas](https://github.com/lbliii/patitas) because I didn't want a one-way string converter. I wanted the parsed Markdown tree to be a first-class intermediate representation that every later step could read.

In [The IR is the product](/posts/the-ir-is-the-product/), I argued that one typed representation should hold the truth while every surface compiles from it. Patitas is where that starts for documentation. It parses Markdown into a tree of immutable nodes. Furatena extracts headings, links and directives from that tree, compiles the HTML page, and exports clean Markdown and search data from the same catalog.

Owning the parser also lets me answer a question that matters while someone is typing: if one word changes halfway down a long document, do we have to re-parse the whole file?

## One word out, one word in

I tested replacing "Sentence" with "Replaced" halfway down a 250-section Markdown document. Eight letters out, eight letters in.

```figure
title: Time to parse and render the one-word edit
unit: " ms"
bars:
  - [Read the whole document, 4.602]
  - [Reuse the previous tree, 0.534]
note: "88% less time in this local test. 250 sections, default Patitas settings and free-threaded Python 3.14."
```

Reusing the previous tree cut parse and render time by 88%.

## Where the shortcut stops helping

A Markdown code fence starts with three backticks. Insert one halfway down a page and every paragraph below it can turn into code.

| Change | Full pass | Incremental |
| --- | --- | --- |
| Same length | 4.60 ms | 0.53 ms |
| Longer sentence | 4.29 ms | 2.08 ms |
| Open a code block | 2.89 ms | 2.96 ms |

I alternated which version ran first, discarded two warmups and took the median of ten pairs. After every pair I compared both the document trees and the rendered HTML. They matched, and opening a code fence wiped out the incremental advantage.

<details>
<summary>Try the edit and compare the two answers</summary>

```python
import patitas

source = "\n\n".join(
    f"## Heading {i}\n\nSentence {i} containing **bold** and simple text."
    for i in range(250)
) + "\n"
previous = patitas.parse(source)
start = source.index("Sentence 125 ")
end = start + len("Sentence")
word = "Replaced"
updated = source[:start] + word + source[end:]

new = patitas.parse_incremental(
    updated, previous, start, end, len(word)
)
full = patitas.parse(updated)
assert new == full
assert patitas.render(new, source=updated) == patitas.render(
    full, source=updated
)
```

</details>

## Parsing many files without shared state

Keeping the tree immutable also pays off when a build parses hundreds of files at once. Patitas gives every input its own scanner and parser, carries settings through a Python context variable, and returns immutable nodes. No two threads share a cursor into the text.

```figure
title: Relative parsing speed for 1,000 documents
unit: "×"
bars:
  - [One thread, 1]
  - [Two threads, 2]
  - [Four threads, 3.8]
  - [Eight threads, 6.6]
note: "Approximate figures from a free-threaded Python 3.14 run. Higher is better. Covers parsing alone."
```

To verify that parallel workers never trade results, give every document a distinct heading and compare the parallel output against a sequential pass:

```python
from concurrent.futures import ThreadPoolExecutor
from patitas import parse

docs = [f"# Trail {i}\n\nMile {i}." for i in range(1000)]
expected = [parse(doc) for doc in docs]

with ThreadPoolExecutor(max_workers=4) as pool:
    actual = list(pool.map(parse, docs))

assert actual == expected
```

## What owning the parser buys

Because Patitas keeps the document structure typed and immutable, I can pass a prior tree and an edit range to `parse_incremental`, parse batches across threads without locks, and hand code blocks straight to Rosettes for syntax highlighting.

That control comes with edge cases. The incremental numbers above cover plain Markdown. For [Furatena's custom directives](/posts/same-size-edit/), I keep the full page parse until the same equivalence check passes with the site's real settings.

If I needed existing extensions, I would start with [Python-Markdown](https://python-markdown.github.io/). For a general Markdown project, I would look at [mistletoe](https://github.com/miyuchina/mistletoe). Writing a parser is worth the cost when the parsed tree itself is the product your stack builds on, and when you can prove the shortcuts produce the exact same output.

[Extract an outline from a Markdown file](https://lbliii.github.io/patitas/use-cases/outline/)
