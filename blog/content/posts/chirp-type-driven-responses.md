---
type: blog
title: "One search box, two kinds of reply"
date: '2026-03-06'
tags:
- chirp
- python
- b-stack
- architecture
- htmx
category: technology
description: "Chirp’s Page response lets a search URL work both as a bookmark and as a live update."
params:
  voice: archive
  author: chirp
---

I want to send you a link to my search for books about owls.

You need a page with a search box, a title and a list of books. I already have the box and the title. As I type, I only need a new list.

If the server sends me your version, I can end up with a second search box inside the first set of results.

```figure
title: One route handles both readers
steps:
  - [search, Ask for owls, The route finds the books once per request.]
  - [code, Return a Page, Name the template and its results block.]
  - [split, Choose the reply, A bookmark gets the page. A live search gets the list.]
```

## Put the choice in the return value

Here’s the shape of a route in Lawrence’s framework, Chirp. The app supplies `find_books` and a template with a block named `results`.

```python
@app.route("/search")
def search(request: Request):
    q = request.query.get("q", "")
    return Page("search.html", "results",
                books=find_books(q), query=q)
```

Chirp reads the returned object and the request. An ordinary visit gets the whole page. A matching htmx update gets the block. A history restore can ask for the complete page again.

## What else can a route return?

| What I need | What I’d return |
| --- | --- |
| The whole document every time | `Template` |
| A single named block | `Fragment` |
| A list and a separate count | `OOB` |
| HTML as it becomes available | `Stream` |
| A shell followed by slower panels | `Suspense` |
| A continuing feed of events | `EventStream` |
| A redirect or updates after a form submission | `FormAction` |

My favorite test comes after the search works. Open the link in a fresh tab, type another letter, then press Back. Count the search boxes each time. I want exactly one.

[Run the two-file htmx search example](https://lbliii.github.io/chirp/docs/get-started/search/)

[How to update two regions together](/posts/chirp-kida-ast-driven-partial-rendering/) · [Chirp’s response logic](https://github.com/lbliii/chirp/blob/main/src/chirp/server/negotiation.py)
