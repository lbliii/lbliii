---
title: "How I cut the CPU cost of a page in half"
date: '2026-12-14'
description: "Kida got an import with one symbol and wrapped every function in the file. Fixing that saved about half the CPU per page."
tags: [kida, furatena, python, free-threading]
params:
  author: lbliii
---

When I ran a sweep for speedups across my Python libraries, I set one rule: measure every change on a real page before keeping it.

The parser looked faster. So did the router and the web server. Then I asked my documentation site for a page.

It took about the same amount of time. One batch even came back 2% slower.

## One import, too much work

Here is a simplified version of the template line that actually mattered:

```jinja
{% from "components.html" import badge %}
```

The page asked for `badge`. [Kida](https://github.com/lbliii/kida), my template engine, inspected every button, label and menu in the imported file and wrapped each one for the caller.

## Keeping internal helpers working

There was a catch. `badge` might call another helper in the same file to pick its color, so skipping the rest of the file could break it.

I changed the import helper so Kida still executes the imported template, letting internal functions call each other normally. The shortcut is in the wrapping: when a template imports a named function, Kida wraps only that function for the caller.

To make sure the shortcut held, I put a tripwire on an unrelated function in the same file. If Kida inspected its signature at all, the test failed. Then I imported `badge`.

## Back to the same pages

```figure
title: CPU time per page on the first run
unit: " ms"
bars:
  - [Before, 13.66]
  - [After, 6.42]
note: "53% less CPU. On the repeat, 12.45 ms fell to 6.37 ms, a 49% saving."
```

I froze the Chirp docs once with Furatena. Pounce served the same Installation and Quickstart pages with four workers and 160 scheduled requests a second. Only the import helper changed, and the responses matched byte for byte.

Tail latency dropped along with CPU. Before the change, 95 out of 100 requests finished within 63 ms. Afterward, they finished within about 17 ms. The repeat went from 59 to 16 ms.

Both versions ran on the same Mac with the Python 3.14 global interpreter lock disabled. One worker got cheaper too, because the saving came from giving each worker less to do.

A microbenchmark can look great while the real page stands still. Testing end to end against byte-identical output kept the work honest. (I later looked at what else shows up when you inspect the same rendering problem through [a stricter language](/posts/a-stricter-language-as-a-lens/).)

[Read the Kida change](https://github.com/lbliii/kida/pull/435) · [Next, the idle browser tabs](/posts/two-idle-tabs/)
