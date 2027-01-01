---
type: blog
title: "Inspecting template variables before rendering, in Jinja2 and Kida"
date: '2026-03-07'
tags:
- kida
- python
- templates
- static-analysis
- free-threading
- ast
- jinja2
- template-engine
category: technology
description: "Find missing template inputs before rendering with Jinja2's meta API, and see how Kida's compiled template IR tracks per-block dependencies for partial page updates."
params:
  author: lbliii
---

Put a navigation menu at the top of a page and a title underneath, then forget to pass the menu. Most template engines let you discover that mistake only when the page renders. I wanted to catch it ahead of time, and I wanted my web framework to know which part of a page needs which data.

```figure
title: Check the template before rendering
steps:
  - [code, Inspect the template, The navigation reads site.menu.]
  - [list, Check the inputs, The caller only supplied page.]
  - [search, Name the gap, The site object is missing.]
```

## What Jinja2 can tell you

You don't need a new template engine just to find missing top-level names. Parse the template and call [Jinja's `find_undeclared_variables`](https://jinja.palletsprojects.com/en/stable/api/#jinja2.meta.find_undeclared_variables), then subtract the keys your route supplies.

```python
from jinja2 import Environment, StrictUndefined, meta

env = Environment(undefined=StrictUndefined)
source = (
    "{% block nav %}{{ site.menu }}{% endblock %}"
    "{% block body %}{{ page.title }}{% endblock %}"
)
context = {"page": {"title": "Home"}}

names = meta.find_undeclared_variables(env.parse(source))
print(sorted(names))                   # ['page', 'site']
print(sorted(names - context.keys()))  # ['site']
```

Use the environment your application already configures so the parser knows your extensions, filters and globals. In Flask, start with `app.jinja_env` and include keys from context processors.

This check has clear limits. It returns top-level names across every branch, including branches a given request skips. Passing `site={}` satisfies the top-level check while still leaving `site.menu` missing, and included templates have to be checked separately. If moving a menu into its own file raises `TemplateNotFound`, [check where Jinja resolves includes](https://lbliii.github.io/kida/docs/tutorials/refactor-safe-templates/#why-jinja2-cannot-find-a-template-in-the-same-folder).

## Treating the compiled template as an IR

In [The IR is the product](/posts/the-ir-is-the-product/), I describe why I compile interfaces from one typed representation. [Kida](https://github.com/lbliii/kida) applies that idea to templates. When Kida compiles a template, it keeps metadata about what the template and each named block depend on.

Here is the same template in Kida (tested with Jinja2 3.1.6 and kida-templates 0.16.1):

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

That prints three answers:

```text
['page', 'site']
['site']
['site.menu']
```

The second answer still has the top-level limit: passing an empty `page` dict doesn't flag the missing `page.title`, so you still render a sample page in tests. The third answer is the one Jinja doesn't give you. Kida knows that `nav` specifically reads `site.menu`, while `body` reads `page.title`.

## Fixing the stale sidebar

That per-block dependency data is why I built both a template engine and a web framework. Consider a common htmx bug: you click *Settings*, the main panel swaps in the settings form, and the sidebar still highlights *Home*.

The template knows where the sidebar lives. The framework, [Chirp](https://github.com/lbliii/chirp), knows which page you just opened. Because Kida exposes named regions and their inputs, Chirp can send the main form and an out-of-band sidebar update in the same response.

```figure
title: Follow a click on Settings
steps:
  - [code, Kida reads the layout, It finds a named sidebar region and its inputs.]
  - [split, Chirp prepares a reply, The form and the updated navigation travel together.]
  - [screen, The browser swaps both, Settings is highlighted beside the new form.]
```

In Kida, the `_oob` suffix marks a region as a candidate for an out-of-band update:

```jinja
{% region sidebar_oob(current_path="/") %}
  {% if current_path == "/settings" %}
    Settings is open
  {% else %}
    Home is open
  {% end %}
{% end %}
```

Chirp reads Kida's region metadata and emits the extra HTML marked `hx-swap-oob` when the layout has a matching target and the needed context is present. The same metadata lets a tool or a coding agent check whether a template edit broke a block's inputs before anything renders.

To test partial updates properly, compare clicking a link against visiting the same URL directly, and check the active sidebar link alongside the main panel.

## Choosing between Jinja2 and Kida

If a site already relies on Jinja2 extensions, start with Jinja2 and its analysis API. If you need independently refreshed page regions, per-block dependency metadata, or parallel renders with immutable configuration snapshots, Kida is worth evaluating.

Either way, test on a real layout from your app: include your custom filters, check escaping and missing values on both versions, and time the full page and the partial sidebar update separately.

[Render one named fragment](https://lbliii.github.io/chirp/docs/build-apps/html-fragments/fragment-blocks/) · [How Chirp chooses a full page or a fragment](/posts/chirp-type-driven-responses/) · [Compare one card as a macro and a typed component](https://lbliii.github.io/kida/docs/tutorials/component-comparison/)
