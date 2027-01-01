---
type: blog
title: "A stricter language as a lens"
date: '2026-12-31'
draft: false
tags:
- blood
- design-probe
- architecture
- performance
- bengal-stack
category: technology
description: "I ported hot spots from my stack into Blood, a pre-alpha systems language, not to rewrite anything but to see what a strict compiler exposes. The fixes went back into the original Python, TypeScript, JavaScript and Swift."
keywords:
- Blood language
- design probe
- hidden effects
params:
  author: lbliii
---

A strict compiler is a good critic. It refuses code a looser language accepts, and each refusal points at something the original left implicit: a file read, a swallowed error, a lock that might never be released. On December 31 my agent team used [Blood](https://github.com/anomalyco/blood), Anomaly's new systems language, as that critic across my vertical stack and the apps on it. We ported one or two hot spots per project into Blood, recorded what the compiler and the redesign exposed, and fixed the real problems in the original code. No Blood code went into any repo.

The idea came from a [Sulat test](https://news.sulat.com/2026/12/23/blood-compiler/) in which two of six AI models ported a fast Rust B-tree to Blood and beat the original. Translated back into Rust, those two designs were as fast or faster, so most of the gain came from the redesign, not the language. Blood's own README calls it "early pre-alpha" and warns that it "will change a lot, with no backward compatibility before 1.0." That rules it out as shipping code for my stack, but it makes a sharp tool for reading code.

## What a strict language makes visible

Blood makes functions declare what they touch and how they fail. A function that reads a file says `needs { std.sys.Fs }`, and one that can fail says `fails` with its error types. A test can swap the real file system or clock for a fake one with `provide`. Blood also checks ownership at compile time, and a `linear` value, such as a lock or a lease, must be released rather than dropped.

Those rules turn hidden behavior into syntax. A Python render that quietly reads an environment variable and the clock has to say so in Blood, and a Swift save that folds five failures into one silent "unavailable" has to name each one.

```figure
title: How a design probe works
steps:
  - [search, "Profile first", "Run a real workload and rank where the time goes. The hot spot is often in a dependency."]
  - [code, "Port one hot spot", "Rewrite one module in Blood, one at a time, and record what needs, fails, ownership and lint expose."]
  - [check, "Fix the original", "Prototype the fix in the real language, prove the output is identical, measure, and land it."]
note: "The Blood port is scratch code. Only the fix in the original language ships."
```

The method is now a shared skill for my agents. Two of its habits mattered as much as the port: profile the whole workflow first, and count operations before timing them, because counts are exact and timings are noisy.

## Elbysodic: the hot spot was in the template engine

The Elbysodic probe is the clearest case, because the real cost was nowhere anyone guessed. Markup parsing, themes and read models added up to almost nothing. A profile showed Kida, my template engine, spending 23.8 of 26.0 seconds across 100 requests inside `_import_macros`. Every `{% from %}` import re-ran the imported template, including its own imports, then wrapped every callable in that namespace, built-ins like `len` included. The thread page ran 219 imports and about 13,000 wrappers per request.

Two fixes followed, at two layers. In Elbysodic's templates, repeated imports from the same component file were merged into one, across 38 templates ([fix](https://github.com/lbliii/elbysodic/pull/432)). Pages rendered 34 to 43% faster. The deeper fix went into Kida, which now caches context-free imported namespaces and repeated includes for the duration of a render ([fix](https://github.com/lbliii/kida/pull/498)). In Kida's benchmarks, repeated macro imports got 70.7% faster and a batch of includes 71.5% faster.

The same probe found a plain bug: a post saying "Tom & Jerry" showed up as `Tom &amp; Jerry` in excerpts. The one-line fix is merged ([fix](https://github.com/lbliii/elbysodic/pull/431)).

```figure
title: Elbysodic thread page, median render time
bars:
  - ["Before the probes", 228]
  - ["After merging repeated imports", 128]
  - ["Plus the Kida cache on Kida main", 19]
unit: " ms"
note: "Medians through Chirp's test client on the seeded thread page. The last bar needs a Kida release and a pin bump before Elbysodic gets it."
```

Measured together, the five main Elbysodic pages went from 128 to 228 ms down to 11 to 19 ms with the import merge and Kida's main branch, and the thread page's wrappers fell from about 13,000 to 64. Elbysodic doesn't have that last step yet, because the Kida fix isn't in a release and Elbysodic has to raise its Kida pin.

Here the profiler did more than the Blood port, which matched Python on 3,280 of 3,294 prose-rendering cases, with its ownership checker catching four slices that needed copies. Porting still helped by forcing an inventory of everything that changes between renders, such as clock reads, CSRF tokens and idempotency keys. Once those were normalized, "identical output" became a check.

## The Bengal libraries: hidden effects and lenient parsing

The Bengal probe ported hot spots from Kida, Pounce, Rosettes and Patitas, and found three correctness problems and three speedups.

- **Kida** timed every default render for slow-render logging, even when nothing had set up logging, reading an environment variable twice and the clock twice per render. The Blood port made that visible, because a pure render had to declare `needs { std.sys.Env, std.sys.Clock }`. Timing now runs only when a log handler is configured ([fix](https://github.com/lbliii/kida/pull/497)), and a small render went from 5.49 µs to 3.69 µs.
- **Pounce**, my web server, accepted a Content-Length of `+5`, `1_0` or ` 5 `, because Python's `int()` is looser than the HTTP spec. Behind a stricter proxy, that is a request-smuggling risk. The fix accepts digits only ([fix](https://github.com/lbliii/pounce/pull/424)). The probe also exposed a split: the sync parser skipped header lines with no colon, while the async parser rejected them. The answer was one strict parser for every worker ([fix](https://github.com/lbliii/pounce/pull/425)).
- **Patitas** used `dict.get(..., [])` where it needed `setdefault`, so an unexpected emphasis delimiter appended into a throwaway list and lost its opener. It is latent, since public Markdown only emits the pre-seeded delimiters, and the two-line fix is merged ([fix](https://github.com/lbliii/patitas/pull/191)).
- **Rosettes** built its HTML output by joining a streaming generator. Building it directly in a list made formatting 15% faster on a 15 KB sample, about 3% end to end ([fix](https://github.com/lbliii/rosettes/pull/64)).

Not every Blood redesign survived the trip back: a faster escape scan in Kida and a flat-array emphasis rewrite in Patitas were no faster in Python, so both were dropped. Plume, Chirp and Milo had no hot spots worth porting in that pass.

## Furatena, Orrery and MCPortal: two scans, two security holes

On the dev tools, declaring file access made a duplicate disk scan obvious. Furatena's incremental freeze hashed every source file in each changed mount, then hashed it again about 40 lines later to save the fingerprint. Reusing the first result made that step about twice as fast, 22.82 ms to 11.47 ms on 600 files. The same pass found missing files silently skipped in the hash and a fingerprint file that wasn't written atomically. That fix is [in review](https://github.com/lbliii/furatena/pull/1023).

Search had a related problem. `DocNode` is a frozen dataclass holding a mutable `meta` dict, so search re-flattened and re-lowercased that metadata on every node on every query, then sorted every match to return the top 12. Caching those fields and keeping only the top results measured about 1.4x faster ([in review](https://github.com/lbliii/furatena/pull/1024)). Blood's linter also flagged functions with several boolean flags that are easy to swap, which led to small typed option objects ([in review](https://github.com/lbliii/furatena/pull/1025)). All three are waiting on review.

The most serious findings were security bugs. Orrery's proof of domain control compared only the last two labels of a hostname, so `attacker.github.io` and `victim.github.io` both reduced to `github.io` and one tenant could pass the check for another. It now uses the Public Suffix List ([fix](https://github.com/lbliii/orrery/pull/661)). MCPortal's origin check stripped the scheme with a regex, so a plain `http://` origin passed on the HTTPS server, and some error and preflight responses dropped their CORS headers. It now parses `Origin` strictly and sends the headers on every response ([fix](https://github.com/lbliii/mcportal/pull/159)).

Orrery's listing parser hid an effect too: the schema module ran `dig` as a subprocess and returned nothing when `dig` was missing, so a broken server looked like a publisher who forgot a TXT record. The lookup moved out of the schema module and now raises a distinct error ([fix](https://github.com/lbliii/orrery/pull/663)). A search speedup skipped keyword scoring that the embedding path threw away ([fix](https://github.com/lbliii/orrery/pull/662)). The probe measured that path 15.5x faster, but a re-measure on the Mac mini found matching barely changed when the embedding work dominates, from 4.70 ms to 4.54 ms. Broad keyword search did get much faster, from 3.43 ms to 0.06 ms.

## Games and studio tools: ownership and swallowed errors

On Workbench, the studio lease tool and both games, the probe found bugs rather than style notes. In the lease tool, releasing a slot deleted the lock file before unlocking it, so two jobs could hold the same slot, and a broken config file turned locking off instead of failing closed. The Blood redesign made each lease a `linear` token that must be handed back. In Workbench's saves, five failure causes collapsed into one silent "unavailable", and two writers could overwrite each other.

In Jelly Jaunt, the trail shifted its whole array on every tick, and a ring buffer measured about 30 times faster with no allocations per frame. In Tumble Trek, the wind-safety check redid about 141 physics solves on every read, and a cached version measured about 8 times faster. A clamp on narrow ledges could push the player to the wrong edge. These became studio fix cards, and the Jelly trail and Trek wind fixes were in progress at the last update I have.

On the shorts pipeline, the frame cache for incremental renders charged its pending-write budget before deciding whether a frame fit, so a rejected frame used up room that smaller frames could have taken. That fix and four other small ones are landed in LbeezrPublisher and SpriteDB. SpriteDB's is on its main branch, and LbeezrPublisher's is on a backup branch while its remote history is sorted out.

## Where Blood got in the way

Blood wasn't free to use as a probe. Its standard library had no regex and no simple streaming SHA-256, so ports fell back to hand-written byte loops or a stand-in hash. Loosely typed data, like Furatena's nested metadata, had to be flattened into typed structs first, a useful design hint but extra work. Loading a whole repo at once used 15 GB of memory in one test, so every probe checked one module at a time, peaking at about 160 to 300 MB.

## The lesson

A language that forces you to declare effects, errors and ownership is a good way to read code you already have, even when you never ship a line of it. It forces the right questions: what does this function touch, which failures does it hide, who owns this resource, and what work repeats on every call? The answers become small fixes in the original language, checked by identical output and honest measurements.

In [The IR is the product](/posts/the-ir-is-the-product/), I argued that one typed representation should hold the truth, with every surface compiled from it. A probe is the same instinct pointed backward: make the implicit explicit, then fix the lowest layer that owns the problem. Once Kida's cache ships in a release, every app that renders Kida templates gets it.

To try this, pick one hot spot from a profile, port it to a stricter language, and treat every compiler refusal as a question about your design. Then throw the port away and fix the original.
