---
type: blog
title: "Why did a capital N change 16 pages?"
date: '2027-01-01'
draft: false
tags:
- blood
- documentation
- provenance
- search
category: technology
description: "I changed one letter in a tutorial. All 16 HTML pages needed publishing. Only one needed a second read."
params:
  author: lbliii
---

I changed the placeholder in a tutorial form from `Plannow` to `PlanNow`. The authentication guide changed, too.

I’d be surprised if you could find a reason to mention that form in the authentication guide. I couldn’t. I still had to publish the page.

In [my first experiment with Blood Web](/posts/where-did-this-example-come-from/), I followed a code example from `llms.txt` back to the source file that owned it. Once I knew where to edit, I wanted a list of the other places I’d need to read before shipping the change.

I made a mistake in how I asked for that list. I asked which files changed.

## Two edits to the same line

Here’s [the line in step five](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/tutorial/step5/tasks.blood#L47). The label and the placeholder both say `New task`. I left the label alone.

```blood
"title", "New task", s.draft, placeholder: "New task", required: true,
```

For the first build after the original, I changed the placeholder to `Plannow`. It’s an awkward name for a task app, but it let me make the next edit exactly one byte long.

| Edit | Markdown files changed | HTML pages changed |
| --- | ---: | ---: |
| New task → Plannow | 1 | 1 |
| Plannow → PlanNow | 1 | 16 |

The same Markdown file changed both times. The build manifest changed both times, too. Only the capital N gave the search index a new filename.

## The indexer reads the original spelling

Blood Web makes the names in its code examples searchable. Adding every word in every example would make for some lousy search results, so [the indexer uses a small rule](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/pkg/web/docs/index.blood#L106-L131). Among words at least three bytes long, it looks for an underscore after the first character or a lowercase letter followed by an uppercase one.

That rule sees the `nN` in `PlanNow`. It works inside a quoted string, too.

My favorite detail is what the indexer saves. The string `plannow` appears once in the new index. It’s lowercase. The capital letter did its job and disappeared.

```figure
title: How the authentication guide picked up the edit
steps:
  - [code, PlanNow, The spelling qualifies the word for search.]
  - [search, plannow, The extra term changes the index and its filename.]
  - [page, Authentication, The page embeds the new index address.]
```

## What I’d ask a reviewer to read

I had Kekkei find the encoded index address inside the search component on each page. For comparison, it replaced just that address with the same marker in both builds. Then it compared the rest of the bytes.

The authentication pages matched. So did fourteen other pairs. The tutorial still differed.

I’d publish all sixteen HTML pages along with the new index. I’d ask a reviewer to read the tutorial and check that the new search term belongs there. I can give them the other fifteen paths if they want to see the evidence.

There’s a trap here for anyone building an incremental publisher. The tutorial fed the index in **both** experiments. The first edit left the index alone. A build system can use that dependency to decide what to check. It needs the result of the check to decide what to send.

## Did that help an agent?

We tried [six review problems](https://github.com/lbliii/kekkei/blob/v0.1.0-beta.2/docs/agent-pilot.md) on the same site, including the original `New task` to `PlanNow` edit. For each problem an agent had to find the source line and name every changed HTML, Markdown and `llms.txt` file. We gave one group ordinary repository tools. The other group had those tools plus Kekkei and a trace we’d already built.

Both groups got every answer right.

The difference was how much came back from their shell commands. The ordinary tools returned 58,529 bytes. With Kekkei the agents retrieved 39,392 bytes, about a third less. That’s a measure of raw command output. We didn’t measure billed tokens or how long a fresh build would take a developer. We also didn’t separate the benefit of the dependency map from the explanation of the indexing rule that came with it.

The next time I run this experiment, I want to give someone a broken example and ask them to fix it. I’d like to see which files they actually open before they’re comfortable shipping the patch.

## Try the two edits

With Blood 0.0.30, unpack [Kekkei beta 2](https://github.com/lbliii/kekkei/releases/tag/v0.1.0-beta.2) and run these commands from its root. They replay [three recorded builds](https://github.com/lbliii/kekkei/tree/v0.1.0-beta.2/examples/search) offline.

```sh
blood run bloodweb.main -- demo control
blood run bloodweb.main -- demo
blood run bloodweb.main -- demo --json
```

Look for `html:auth/index.html` in the last report. It’s under `reference_only`. That’s the list I was missing the first time around.
