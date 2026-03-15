# Front Matter Template for lbliii Blog Posts

Aligned with existing posts in [blog/content/posts/](blog/content/posts/).

## Standard post (no series)

```yaml
---
type: blog
title: "Post Title — Subtitle"
date: 'YYYY-MM-DD'
tags:
- primary-topic
- python
- b-stack
- secondary-tags
category: technology
description: "150-160 char description with primary keyword and year where relevant."
keywords:
- primary-keyword
- long-tail-keyword
- secondary-keyword
params:
  author: lbliii
---
```

## Series post (free-threading)

```yaml
---
type: blog
title: "Post Title — Subtitle"
date: 'YYYY-MM-DD'
series:
  id: nogil
  name: "Free-Threading in the Bengal Ecosystem"
  part: N
  total: 6
tags:
- library-name
- python
- free-threading
- b-stack
- architecture
category: technology
description: "150-160 char description."
params:
  author: library-name
---
```

## Field notes

- **description**: 150–160 chars, include primary keyword
- **keywords**: 3–5 per post (front matter `keywords` if theme supports; else in body)
- **params.author**: `lbliii` for meta/story posts, library name for library-specific posts
