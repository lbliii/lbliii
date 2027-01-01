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
- web-framework
category: technology
description: "One Chirp route returns a single typed Page value, and the framework compiles either a full HTML page or a named fragment depending on the request."
params:
  author: lbliii
---

Suppose I send you a link to my search for books about owls. When you open that bookmark, you need a complete page: title, search box and results. When I type another letter into my own search box, I already have the title and the box, so I only need a new list of results.

If the server sends me your full page, I get a second search box nested inside my results. If I write two separate routes to avoid that, the query logic and template context now have two places to drift.

```figure
title: One route handles both readers
steps:
  - [search, Ask for owls, The route finds the books once per request.]
  - [code, Return a Page, Name the template and its results block.]
  - [split, Choose the reply, A bookmark gets the page. A live search gets the list.]
```

## One typed return value, every reply

This is the same pattern I wrote about in [The IR is the product](/posts/the-ir-is-the-product/): put the meaning of the response in one typed value, and let the framework compile the right surface for the caller.

In [Chirp](https://github.com/lbliii/chirp), a route doesn't branch on htmx headers or duplicate its rendering code. It returns a `Page` that names both the full template and the block to update:

```python
@app.route("/search")
def search(request: Request):
    q = request.query.get("q", "")
    return Page("search.html", "results",
                books=find_books(q), query=q)
```

Chirp inspects the `Page` value and the incoming request. A normal browser visit gets the whole template. A matching htmx update gets only the `results` block. A browser history restore asks for the complete page again, and Chirp renders it from the same return value.

## Other typed replies

The same approach covers the other response shapes a server-rendered app needs: `Template` for a full document every time, `Fragment` for one named block, `OOB` when a route updates two regions together, `Stream` and `Suspense` for incremental HTML, `EventStream` for live feeds, and `FormAction` for post-submit redirects or fragment updates. The route declares what it is returning; Chirp handles the HTTP details.

The best test for this pattern comes after search already works. Open the search URL in a fresh tab, type another letter, then press Back. Count the search boxes at every step. There should be exactly one.

[Run the two-file htmx search example](https://lbliii.github.io/chirp/docs/get-started/search/) · [How Kida and Chirp update two regions together](/posts/kida-static-analysis-templates/)
