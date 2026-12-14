---
title: "The edit that stayed the same size"
date: '2026-12-12'
draft: true
description: "What a three-letter edit taught me about instant documentation previews, stale tabs, and the value of a slow rebuild."
tags: [furatena, patitas, documentation]
params:
  author: lbliii
---

Here's a test for a documentation tool. Put this in a code example.

```python
color = "red"
```

Change `red` to `tan`.

Same number of lines. Same number of bytes. Same start and end positions for the code block. If your preview still says `red`, congratulations. You've built a very fast way to look at yesterday.

## I write with the preview open

I work on documentation for a living. When I'm trying out a sentence, I want the time between an edit and seeing it on the page to be short enough that I'm still thinking about the sentence.

That's the reason I built Furatena's preview around the page I'm working on. A full publication has jobs to do that I don't need to wait for after every keystroke.

The hard part is deciding which jobs I can afford to skip.

A code block can point back into the original source. Its shape and coordinates can survive an edit perfectly intact while the bytes it points at change. And a page can pull in another file that pulls in a third. The file open in my editor might look exactly the way I left it.

I kept a full parse of the affected page, with its actual configuration. That includes the site's custom roles, directives, and references. I also kept a much slower implementation around as a very opinionated second reader.

## Ask the slow version

Make an edit. Let the live catalog update. Independently build a fresh catalog from the same files. Compare what a reader would get.

Try the three-letter change. Edit the innermost include. Remove a link and check the page it *used* to point to. Put two headings called Parameters on one page and follow the links back from search.

That last one caught a particularly writerly bug. The HTML could tell the two sections apart while another representation sent both links to the first one. The page looked fine. The person who followed the second link had a different experience.

## Then open another tab

I can make a preview appear reliable by testing it in exactly one window. A notification that disappears when the first tab reads it works beautifully there.

Furatena now remembers the latest revision for each affected page. Each tab can tell whether it has seen that revision. If an older response is on the way when another edit lands, there's still a newer version to fetch. If I'm typing, a refresh has to leave my unsaved text alone.

I still want the full build. I want it for publishing, and I want it sitting next to the fast path in the tests, disagreeing with it as loudly as possible.

I just don't want to wait for it to change a color.

[Read the Furatena change](https://github.com/lbliii/furatena/pull/777) · [How the parser handles edits](https://github.com/lbliii/patitas/pull/126)
