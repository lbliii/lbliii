---
title: "How I direct coding agents"
date: '2026-12-14'
description: "How I steer coding agents on performance and design work: name the delay a user feels, measure every idea, count where the cost moved, and decide from a concrete example."
tags: [ai, python, engineering]
params:
  author: lbliii
---

When I send coding agents looking for performance wins, I rarely start with a target number of requests per second. I start with a delay a person actually feels.

In my documentation platform, Furatena, I wanted to fix a typo in a sentence and see the update right away without waiting for a full site rebuild. That gave my agents a sharper question than any benchmark target, and one that carried across half a dozen projects:

**What are we making somebody wait for that they don't need yet?**

## Carrying one idea across the stack

Once an agent finds a win in one project, I ask where else the same idea applies and what would make it a bad fit there.

In Elbysodic, my forum app, you can type a post with the preview pane closed. The editor was still formatting the preview on every keystroke. Moving that formatting to the moment someone opens the preview dropped the time to process 40 keystrokes from 48.7 milliseconds to 5.9 milliseconds in a browser test, while opening the preview cost about 1.85 milliseconds. Every edit still saved and the finished preview matched ([the change](https://github.com/lbliii/elbysodic/pull/421)).

A conversation that started with free-threaded Python ended up saving time in a browser without touching a single Python thread, because the underlying question was about unnecessary work, not about threads.

## Make the agent find the bill

I let agents explore ideas in parallel, with one rule: measure every idea before keeping it, and count what got worse.

In Plume, my typed page format, I wanted readers to see a new message as soon as it was saved. The first prototype woke readers on every write. It felt quick, until we counted how often readers went back to the database.

```figure
title: Database reads in four seconds
bars:
  - [Before, 80]
  - [Wake on every write, 803]
note: "Local Plume experiment at 400 writes a second. Each trip to the database costs work. Lower is better here."
```

I threw that version away. The version I shipped wakes readers quickly after a quiet spell and groups messages when traffic is busy ([the change](https://github.com/lbliii/plume/pull/32)).

An agent can optimize a single number easily. Requiring it to report the bill catches the cases where work only moved to another click or multiplied database reads by ten.

## Keep the numbers honest

When we finished a round of speedups across the stack, I wanted a clean summary. We had cut development reload CPU for eight browser tabs by 94%, and we had cut the wait from saving a file to seeing a preview by 74%.

Averaging those two numbers into 84% would have been meaningless, because one measures CPU work and the other measures wall-clock waiting. Instead, I put [five separate measurements side by side](/posts/one-save-eight-tabs/), each with its workload and tradeoff.

The same discipline applies to shipping. When work spans several repositories, I don't need to review every line by hand, but I do decide what gets merged and published.

## Decide from a concrete example

The fastest way to make a design call with an agent is to ask for a small reproduction instead of an implementation debate.

In Furatena, putting two sections named *Parameters* on one page gave each section its own link in the rendered HTML, while the exported document data pointed both links to the first section. Seeing that broken second link made the decision obvious: [line up the exported links with the HTML](/posts/same-size-edit/) everywhere while keeping existing bookmarks working.

That is the difference between a slow back-and-forth and a quick call. A question about how to generate section IDs forces me to read the internals first. A broken link and a clear tradeoff let me decide immediately.

## The assignment I reuse

Here is the structure I use when I point an agent at a performance problem:

> A writer needs to see one changed sentence. The rest of the site can wait. Find another place we make someone wait for work they don't need yet. Try one change. Show me what got faster, who paid for it, and what would make you throw it away.

The first two sentences do most of the work. An agent can try a hundred ways to speed up a full build. Naming the person in the middle of a thought tells it which work actually matters.
