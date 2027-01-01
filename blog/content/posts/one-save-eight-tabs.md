---
title: "One save, eight tabs"
date: '2026-12-14'
description: "Eight tabs watched the same files. Sharing the work cut reload CPU by 94% in a local test. Here is how I found the same mistake across my stack."
tags: [python, free-threading, chirp, furatena]
params:
  author: lbliii
---

Before retiring an older Python project called Purr, I combed through it for ideas worth keeping. I came back with a faster way to preview documentation, then asked where else in my stack the same idea applied.

That question led me to eight browser tabs, all checking the same stylesheet.

In [Chirp](https://github.com/lbliii/chirp), my web framework, every development tab had its own reload loop. Wait a bit. Check the files. Tell the browser what changed. The loop was simple, but paying for it eight times was pure waste.

```figure
title: CPU time for three edits with eight tabs open
unit: " ms"
bars:
  - [Before, 611.89]
  - [After, 38.28]
note: "94% less CPU in development reload. Mean of two runs per version, 500 templates and one stylesheet. Both versions used free-threaded Python 3.14."
```

## One watcher per event loop

I gave each app one shared file watcher per event loop. The loop hands the filesystem scan to a worker thread, and each browser tab keeps its own place in line for a refresh. When the last tab closes, the watcher stops.

The shared task starts with an empty Python context. Otherwise the first tab's request data could travel along with everyone else's updates.

I also stopped scanning overlapping folders twice and gave recently edited files a few extra checks. The chart above measures all three changes together.

## Which updates can be skipped?

Borrowing an idea from an older project only counts if the newer apps stay correct. To test that, I gave one tab a head start and let another fall behind while saving a stylesheet, a page, and then the stylesheet again.

The busy tab refreshes as it goes. When the slow tab catches up, it still needs the full page. If it only hears about the final stylesheet edit, it misses the new text.

**Which updates can I safely forget?** The answer changes from project to project.

A documentation preview can skip straight to the latest page. A chat transcript needs every message. In [Plume](https://github.com/lbliii/plume), my typed page format, several notifications can share a single wakeup because the messages themselves remain in SQLite, in order.

At 400 writes per second, my first attempt to wake Plume's readers faster pushed database reads from 80 to 803 in four seconds. I threw that version away and shipped one that wakes readers immediately after a quiet spell and groups writes when traffic is busy.

## What I saved across the stack

Each row compares one job before and after a change on a local Mac, across Chirp, [Pounce](https://github.com/lbliii/pounce) (my ASGI server), Elbysodic (my forum app), Plume, and [Furatena](https://github.com/lbliii/furatena) (my documentation platform). Some measure CPU work, others measure wall-clock waiting, so there is no honest way to average them into one percentage. The Python comparisons used free threading on both sides.

| Job | Time (ms) | Saved |
| --- | --- | --- |
| Chirp · reload CPU | 612 → 38 | 94% |
| Pounce · scan CPU | 22.35 → 2.75 | 88% |
| Forum · 40 keystrokes | 48.7 → 5.9 | 88% |
| Plume · delivery delay | 28.22 → 4.48 | 84% |
| Furatena · save to preview | 689 → 182 | 74% |

<details>
<summary>What each test measured and what it cost</summary>

**Pounce** watched 601 files beside 3,000 ignored ones. Skipping excluded folders helped most there. Without the ignored tree the same scan went from 4.52 to 2.59 ms of CPU.

**The forum** saved every keystroke in a 16,540-character draft. Waiting to format the preview until someone opened it moved about 1.85 ms of work to that click. Chromium showed identical HTML. This was a browser improvement.

**Plume** had eight readers and eight local writes per second. Median delay fell, but database reads rose from 115 to 142 over six seconds. At 400 writes per second, the reader grouped notifications. Median delay stayed around 26 ms and reads went from 119 to 122. A separate writer process still relies on polling.

**Furatena** timed five edits per mode on a 12-page site. The clock stopped after Chromium showed the expected text and had two frames to paint. [The three-letter edit](/posts/same-size-edit/) explains what can go wrong.

</details>

## A test to write before you build

1. Open one tab, save once and count the expensive operations.
2. Open eight tabs, save once and count again.
3. Pause one tab. Change the stylesheet, the page and the stylesheet again. Verify that the paused tab gets the new page when it catches up.
4. Close all the tabs. Verify that the scans stop.

## A small experiment to steal

Run this with `PYTHON_GIL=0 python3.14t example.py`. Three jobs report finished revisions that may arrive out of order. The reader only wants the newest one.

<details>
<summary>Show the runnable Python example</summary>

```python
import asyncio
import sys
from concurrent.futures import ThreadPoolExecutor
from contextvars import Context
from threading import Lock


class Latest:
    def __init__(self):
        self.loop = asyncio.get_running_loop()
        self.ready = asyncio.Event()
        self.lock = Lock()
        self.revision = 0
        self.pending = False

    def published(self, revision):
        # Called from worker threads after a successful commit.
        with self.lock:
            if revision <= self.revision:
                return
            self.revision = revision
            if self.pending:
                return
            self.pending = True
        self.loop.call_soon_threadsafe(self.ready.set, context=Context())

    async def take(self):
        # Only the owning event loop touches the asyncio event.
        await self.ready.wait()
        self.ready.clear()
        with self.lock:
            self.pending = False
            return self.revision


async def main():
    assert not sys._is_gil_enabled()
    inbox = Latest()
    loop = asyncio.get_running_loop()
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = [
            loop.run_in_executor(pool, inbox.published, n)
            for n in (40, 42, 41)
        ]
        await asyncio.gather(*jobs)
        assert await asyncio.wait_for(inbox.take(), 1) == 42
        await loop.run_in_executor(pool, inbox.published, 43)
        assert await asyncio.wait_for(inbox.take(), 1) == 43


asyncio.run(main())
```

</details>

The lock protects one shared revision. Only the event loop touches its wakeup signal. Each reader gets a separate inbox, and the loop stays alive until the writers finish. In an app, fetch the latest page with that reader's permissions.

My favorite test costs almost nothing: open a second tab and count the expensive operations again. Which ones actually needed to double?

[Chirp's shared watcher](https://github.com/lbliii/chirp/pull/1158) · [Pounce's scan](https://github.com/lbliii/pounce/pull/361) · [The composer](https://github.com/lbliii/elbysodic/pull/421) · [Plume's reader](https://github.com/lbliii/plume/pull/32)
