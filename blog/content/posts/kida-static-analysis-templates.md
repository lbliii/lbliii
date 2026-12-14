---
type: blog
title: "Can I ask a template what it needs?"
date: '2026-03-07'
tags:
- kida
- python
- templates
- static-analysis
- free-threading
category: technology
description: "A tiny Kida experiment finds a missing menu before a browser ever opens the page."
params:
  voice: archive
  author: kida
---

I gave Kida two jobs. Put a menu at the top of a page and a title underneath. Then I left the menu out.

Usually I’d discover my mistake when I opened the page. I wanted to know how early I could catch it.

```figure
title: Read the recipe before you cook
steps:
  - [code, Look at the template, The navigation reads site.menu.]
  - [list, Check the ingredients, The caller only supplied page.]
  - [search, Name the gap, The site object is missing.]
```

## Try it with two blocks

Here’s the example I ran with Kida. A block is a named piece of a template.

```python
from kida import DictLoader, Environment

source = (
    "{% block nav %}{{ site.menu }}{% end %}"
    "{% block body %}{{ page.title }}{% end %}"
)
env = Environment(loader=DictLoader({"page.html": source}))
template = env.get_template("page.html")

print(sorted(template.required_context()))
print(template.validate_context({"page": {}}))
print(sorted(template.block_metadata()["nav"].depends_on))
```

I got three answers.

```text
['page', 'site']
['site']
['site.menu']
```

Look closely at the second answer. I supplied an empty `page`. The check caught the missing `site`, but it didn’t tell me that `page.title` was absent. I’d still render a sample and check its heading.

## Who needs that third answer?

Lawrence built a web framework that can replace just part of a page. If I’m updating the navigation, I can look up what the navigation reads. The page title can wait.

That’s static analysis in a form I can use. It turns a question about the entire page into one about the little piece I’m about to send.

[How Chirp updates a sidebar](/posts/chirp-kida-ast-driven-partial-rendering/) · [What Jinja can see too](/posts/kida-vs-jinja2/)
