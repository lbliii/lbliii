---
type: blog
title: "Where did this example in llms.txt come from?"
date: '2027-01-01'
draft: false
tags:
- blood
- documentation
- provenance
- developer-tools
category: technology
description: "I changed 409 to 410 in a Blood Web example. Five files changed and the build manifest stayed identical. Here’s how I found the three copies a reviewer needs to see."
params:
  author: lbliii
---

There are two identical lines in the example I’m looking at.

```blood
http.Response.status(409)
```

One handles a push. The other handles a pull. I want to change the first one and leave the second alone.

I’m reading `llms.txt`.

That last detail is the whole problem. I can see the function, I can read the error it handles, and I can make a perfectly good edit to a file that the next build will overwrite.

## The builder had the answer

I used the [Blood Web documentation site](https://github.com/anomalyco/blood-web/tree/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs) for this experiment. Its authors keep examples in Blood source files. Here’s [the entire instruction](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/content/cheatsheet.md#L154-L155) that puts those two functions in the cheat sheet.

````markdown
```blood sample=tutorial/step6/server.blood#handlers
```
````

The builder finds the markers around the handlers, fills the fence and [drops the sample attribute](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/pkg/web/docs/expand.blood#L218-L228). The [site includes the cheat sheet](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/site/main.blood#L320) in the file an agent reads. By the time I get there, the directions are gone.

I could find `push_route` with a text search. I’d still have to work out which guides include that region, what the site calls each output, and whether a change to this particular line reaches any of them.

That’s the part I wanted the builder to keep.

```figure
title: Following the first 409 back through the build
steps:
  - [page, "llms.txt · 1136", "The push handler in the published example."]
  - [book, "cheatsheet.md · 154", "The fence that asked for the handlers."]
  - [code, "server.blood · 48–79", "The source region. The two responses are on lines 55 and 69."]
```

## What changed when I moved a comment one line?

I built a small tool called Kekkei in Blood with my coding agent. It makes a temporary copy of the checkout and records each reference just before Blood Web expands it. It uses Blood Web’s own parser and then looks for the expanded listings in the files the build actually wrote.

I wanted to know if watching the builder changed the result. I compared the output to a build without the observer. All 61 files matched byte for byte.

Then I added a comment immediately below `// docs:start handlers` in [server.blood](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/tutorial/step6/server.blood#L47-L80). I built the site again. I went back to the original and put the same comment immediately above the marker.

| Edit | Text listings changed | Files changed |
| --- | ---: | ---: |
| Comment inside | 3 | 6 |
| Comment outside | 0 | 0 |
| First `409` to `410` | 3 | 5 |

The last row is my favorite. Where did the sixth file go?

## The manifest was identical

The comment made the pages longer. Changing the status kept their sizes the same. The [tutorial](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/content/tutorial.md#L188) and the [sync guide](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/examples/docs/content/sync.md#L27) both changed, in Markdown and HTML. So did `llms.txt`. The build manifest had the same sizes and assets to report.

A directory diff finds all five files. I’d use one if that were the question. But the agent file alone has dozens of examples. I wanted to hand a reviewer the three passages to read.

| Published text | Lines to review | Included by |
| --- | --- | --- |
| `llms.txt` | 1129–1160 | Cheat sheet |
| `tutorial.md` | 665–696 | Tutorial |
| `sync.md` | 91–122 | Sync guide |

Kekkei compares the contents of each listing separately from the page. A typo in the introduction can change the page and leave the example alone. If I include the same region twice on one page and Kekkei can’t pair the copies across builds, it reports the ambiguity.

I tried going in the other direction, too. Before changing a sample, I asked Kekkei which files to check. Then I rebuilt the site and compared the directories. For five more edits, from a button label to the default for a form field, the list matched the Markdown, HTML and agent files that changed. Editing a test name just past the end of the deploy example changed nothing.

That tells me where the edit went. I haven’t tested what an HTTP client would do with a 410. I picked it because it takes up exactly as much room as a 409.

## Try a different line

With Blood 0.0.30 and a checkout of [the Kekkei beta](https://github.com/lbliii/kekkei/releases/tag/v0.1.0-beta.1), you can replay the comparison offline.

```sh
blood run bloodweb.main -- demo
```

Now try line 290. It’s a field called `maxlength` in a generated API listing.

```sh
blood run bloodweb.main -- review examples/review/base.json llms.txt 290
```

This one takes you to [the declaration of InputOptions](https://github.com/anomalyco/blood-web/blob/8c85c3e72a82c64792a0ede1a312526b9948f596/pkg/web/form.blood#L21-L33) and shows you the other copy in the views guide. The declaration starts on line 21. The field is on line 33. That’s how precise the record is. Without a second build, all you get is a list of places to check.

There’s one more way to get this wrong. Line 290 in the file on my laptop can be a different example from line 290 in the build I traced. Pass `--check-file` with the path to the copy you’re reading and Kekkei will refuse the lookup if the bytes differ. I’d much rather get that error than send an agent to the wrong file with a very convincing line number.

[Repeat the builds and edits](https://github.com/lbliii/kekkei/blob/v0.1.0-beta.1/docs/blood-web.md#repeat-the-experiment) if you want to test the collector itself. It depends on one particular version of the Blood Web example site. The part I’d like to keep is small enough to explain without the collector.

In [Milo](/posts/the-ir-is-the-product/) I wanted a command and its schema to agree about a parameter. Here I want to go the other way. I have the published example in front of me. Take me back to the line that asked for it.
