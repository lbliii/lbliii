---
type: blog
title: "How to list Jinja2 template variables before rendering"
date: '2026-03-07'
tags:
- kida
- python
- templates
- static-analysis
- free-threading
category: technology
description: "Find missing inputs with Jinja2’s meta API, test conditional branches and see which Kida block needs the missing name."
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

## List the names in Jinja2

To see which names a template reads from its context, parse the source and call [Jinja’s find_undeclared_variables](https://jinja.palletsprojects.com/en/stable/api/#jinja2.meta.find_undeclared_variables). Subtract the keys your application supplies to see what you missed.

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

The page title is present. The navigation needs a value for `site`. Rendering the whole template with this context raises `'site' is undefined`. You can fix this example by supplying `site={"menu": "Docs"}` alongside `page`.

Use the environment your application already configures so the parser knows its extensions, filters and globals. In Flask, start with `app.jinja_env`. Include the values supplied by context processors when you check your data.

## Does this catch every missing field?

The list contains top-level names the template can read. It includes possible branches, even ones a particular request skips. Passing an empty dictionary for `site` satisfies a top-level check, but still leaves `site.menu` missing. Test the render paths you actually use. Check included templates separately. If moving the menu into its own file gives you `TemplateNotFound`, [check where Jinja starts looking for the include](https://lbliii.github.io/kida/docs/tutorials/refactor-safe-templates/#why-jinja2-cannot-find-a-template-in-the-same-folder) before changing the data you pass in.

If you only need to distinguish a missing argument from a false value, use `{% if flag is defined %}`. For a required form, make sure every route that renders the page passes the form, including the branch that redisplays validation errors.

I used Jinja2 3.1.6 and kida-templates 0.16.1 for this comparison.

## Find the block in Kida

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
