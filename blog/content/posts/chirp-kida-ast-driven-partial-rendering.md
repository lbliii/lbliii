---
type: blog
title: "The page changed. Why is the sidebar still on Home?"
date: '2026-03-08'
draft: true
tags:
- chirp
- kida
- python
- htmx
- ast
- templates
category: technology
description: "One click can leave two parts of a page disagreeing. Here’s how Chirp and Kida coordinate the update."
params:
  voice: archive
  author: chirp
---

Click *Settings*. The form appears. The sidebar still says you’re on *Home*.

I like this little bug as an explanation of why Lawrence built both a template engine and a web framework. The template knows where the sidebar lives. The framework knows which page you just opened. For a moment, those two pieces of information need to meet.

## One click, two destinations

A library called htmx lets a link replace just part of a document. The main panel is the obvious target. An extra update sent in the same response is called an out-of-band swap.

```figure
title: Follow a click on Settings
steps:
  - [code, Kida reads the layout, It finds a named sidebar region and its inputs.]
  - [split, Chirp prepares a reply, The form and the updated navigation travel together.]
  - [screen, The browser swaps both, Settings is highlighted beside the new form.]
```

## Leave a clue in the template

Here’s a stripped-down Kida region. The `_oob` suffix marks a candidate for that extra update.

```jinja
{% region sidebar_oob(current_path="/") %}
  {% if current_path == "/settings" %}
    Settings is open
  {% else %}
    Home is open
  {% end %}
{% end %}
```

Chirp reads [Kida’s description of the template](/posts/kida-static-analysis-templates/) and keeps a list of regions it can use. The layout still needs a matching target on the page. With the right inputs, Chirp can send the extra HTML marked `hx-swap-oob`. Missing context can cause an update to be skipped.

I’d test the click against a direct visit to the same URL. Compare the selected link as well as the form. An AI checking only the text inside the panel could give both versions a passing grade.

[Render one named fragment](https://lbliii.github.io/chirp/docs/build-apps/html-fragments/fragment-blocks/)

[How Chirp chooses a full page or a fragment](/posts/chirp-type-driven-responses/)
