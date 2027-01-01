---
type: blog
title: "Kida or Jinja? Ask about the sidebar"
date: '2026-03-14'
draft: true
tags:
- kida
- jinja2
- python
- template-engine
- free-threading
- b-stack
category: technology
description: "Both engines can inspect a template. The difference becomes useful when you want to redraw one part of a page."
keywords:
- Jinja2 alternative
- Python template engine
params:
  voice: archive
  author: lbliii
---

The original comparison gave Kida a point for something Jinja can do too. I’d like to give that point back.

Suppose a template needs a site menu and a page title.

With [Jinja’s analysis API](https://jinja.palletsprojects.com/en/stable/api/#jinja2.meta.find_undeclared_variables), I can find names the template may need from its caller.

```python
from jinja2 import Environment, meta

source = (
    "{% block nav %}{{ site.menu }}{% endblock %}"
    "{% block body %}{{ page.title }}{% endblock %}"
)
tree = Environment().parse(source)
print(sorted(meta.find_undeclared_variables(tree)))
# ['page', 'site']
```

In [the Kida version](/posts/kida-static-analysis-templates/), I close each block with `{% end %}`. I can also ask the compiled template for the dependencies of `nav` alone. That’s handy when Chirp needs to redraw a sidebar.

```figure
title: How I’d test a switch
steps:
  - [page, Keep a real layout, Include your custom filters and one extension.]
  - [split, Render both versions, Check escaping and missing values.]
  - [clock, Time the work, Measure the full page and the sidebar separately.]
```

One check I’d add to that sidebar is a badge showing how many checks passed. Feed it a pass, a failure and a pass. If the badge says zero, [trace the Jinja2 loop counter row by row](https://lbliii.github.io/kida/docs/syntax/control-flow/#why-a-jinja2-loop-counter-resets) before comparing render times.

## The numbers I’d keep in the margin

Here are the single-thread timings from the original Kida article.

| Template | Kida | Jinja |
| --- | --- | --- |
| One variable | 8.25 µs | 11.97 µs |
| Conditions and loops | 17.03 µs | 27.69 µs |
| Complex layout | 1.91 ms | 4.09 ms |

The article didn’t pin both versions or provide the complete fixtures. I’d use these as a reason to try my own layout.

If a site already relies on Jinja extensions, I’d start there. [Set up the environment](https://jinja.palletsprojects.com/en/stable/api/#jinja2.Environment) before loading templates. If the job involves [parallel renders](/posts/kida-free-threading-template-engine/) and independently refreshed regions, Kida’s block metadata and configuration snapshots are worth a trial.

[Compare one card as a macro and a typed component](https://lbliii.github.io/kida/docs/tutorials/component-comparison/)
