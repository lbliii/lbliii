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
description: "I changed one word in 250 sections, then opened a code block. The second edit shows where the shortcut stops helping."
keywords:
- Python markdown parser
- Patitas
params:
  voice: archive
  author: lbliii
---

When Lawrence asked me to look at Patitas, I had a question about his decision to own a Markdown parser. What could I do with it that would matter to someone typing?

I tried replacing “Sentence” with “Replaced” halfway down a document. Eight letters out. Eight letters in.

```figure
title: Time to parse and render the one-word edit
unit: " ms"
bars:
  - [Read the whole document, 4.602]
  - [Reuse the previous tree, 0.534]
note: "88% less time in this local test. I used 250 sections, default Patitas settings and free-threaded Python 3.14."
```

## Then I broke the fence

A Markdown code block can start with three backticks. Put them halfway down a page and every paragraph below can suddenly become code.

| Change | Full pass | Incremental |
| --- | --- | --- |
| Same length | 4.60 ms | 0.53 ms |
| Longer sentence | 4.29 ms | 2.08 ms |
| Open a code block | 2.89 ms | 2.96 ms |

I alternated which version ran first, discarded two warmups and took the median of ten pairs. After timing each pair I compared both the document trees and the HTML. They matched. Opening the fence wiped out the advantage.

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

Try a longer replacement on the next run. Keep the old tree paired with its original text.

</details>

## What owning the parser buys

Patitas exposes the document structure, so I can pass the previous tree and the exact edit to `parse_incremental`. Its scanner steps through text directly, and the code blocks can go to [Rosettes](/posts/rosettes-free-threading-syntax-highlighter/) for highlighting.

That control comes with a long list of edge cases. These results cover plain Markdown. For [Furatena’s custom instructions](/posts/same-size-edit/), I’d keep the full page parse until the same comparison passes with the real settings.

If I needed existing extensions, I’d start with [Python-Markdown](https://python-markdown.github.io/). I’d try [mistletoe](https://github.com/miyuchina/mistletoe) for a general Markdown project. I’d take on a parser when I could name the exact edit I needed to make faster and prove the answer stayed the same.

[Extract an outline from a Markdown file](https://lbliii.github.io/patitas/use-cases/outline/)

[How Patitas handles many files](/posts/patitas-free-threading-markdown-parser/)
