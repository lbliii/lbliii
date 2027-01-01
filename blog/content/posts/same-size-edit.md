---
title: "The edit that stayed the same size"
date: '2026-12-14'
description: "Changing red to tan catches stale previews that bigger edits miss. A faster watcher cut the save-to-preview wait from 689 to 182 milliseconds on a small site."
tags: [furatena, patitas, documentation]
params:
  author: lbliii
---

In [Furatena](https://github.com/lbliii/furatena), my documentation platform, a writer shouldn't wait for a full site rebuild just to see one edited sentence. To test incremental preview updates properly, I started with a tiny edit:

```python
color = "red"
```

Change `"red"` to `"tan"`. Same number of lines. Same number of bytes. Even the quotation marks stay in the same place.

If the preview still says `red`, you have found a staleness bug that a larger edit would hide.

## The address stayed the same

A parsed code block can store its byte range in the source file. If you replace three letters with three different letters, the byte range stays identical while the content changes.

Furatena re-parses the edited page using the site's real Markdown settings so custom directives behave identically to a full build. The bigger win was cutting the wait *before* that rebuild even starts.

```figure
title: From saving a file to seeing the change
unit: " ms"
bars:
  - [Regular polling, 688.65]
  - [Open page checks and wakeups, 182.35]
note: "74% less waiting. Median of five edits per version on a local 12-page site, with the full stack running on free-threaded Python 3.14."
```

The watcher checks open files more frequently. Once the file size and modification time match across two checks, it wakes the waiting tabs. Each tab checks its own access and fetches the latest version, while a slower sweep covers the rest of the site.

## Fast enough to see half a save

Faster polling uncovered a race of its own. I wrote half a page, paused 38 milliseconds across a scheduled scan, and finished the file. The quick check waited, while the ordinary scan jumped in and published the half-written file.

Now both paths wait for an open file to settle across two matching checks. If you control the editor, writing to a temporary file and swapping it into place gives an even stronger guarantee.

## Compare incremental output against a clean build

An incremental preview is only useful if it agrees with a clean build from scratch. I test three edits that catch stale state quickly:

- **Remove a link from page A.** Check page B, the page it used to point to, and verify that the backlink disappears in both an incremental update and a clean build.
- **Open two tabs and edit while the first reply is still in flight.** Verify both tabs and any unsaved text.
- **Give two sections the same heading.** Follow the second search result.

That third test caught a real divergence in Furatena: two sections named *Parameters* on the same page received distinct anchors in the rendered HTML, while the exported document data pointed both entries to the first section. Because [one catalog produces every surface](/posts/the-ir-is-the-product/), fixing heading IDs in one place brought the HTML, search results and exported data back into agreement while keeping existing page links working.

For timing, I waited until Chromium showed the new text and had two frames to paint it. A fast screenshot of the wrong color earns no credit.

[The original correctness fix](https://github.com/lbliii/furatena/pull/777) · [The preview benchmark](https://github.com/lbliii/furatena/blob/main/scripts/benchmark_author_preview.py) · [Watcher changes](https://github.com/lbliii/furatena/pull/791) · [When is it worth writing a Markdown parser?](/posts/why-we-wrote-our-own-markdown-parser/)
