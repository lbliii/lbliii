---
type: blog
title: "Furatena: giving an agent the whole documentation lifecycle"
date: '2026-12-31'
draft: false
series:
  id: agent-interface
  name: "Build for the agent's interface"
  part: 3
  total: 4
tags:
- agents
- documentation
- mcp
- search
- evals
- furatena
category: technology
description: "Furatena lets an agent draft, publish, test, measure and fix documentation, with proof each step worked. This post follows that loop, the guards on its writes, and what its search evals found."
keywords:
- documentation
- agent workflow
- retrieval evaluation
- content IR
params:
  author: lbliii
---

Documentation is no longer written and read only by people. An agent drafts a page, another agent searches the published site for an answer, and both need to know whether the result is right. A docs site that only renders pages leaves that checking to whoever happens to look.

[Furatena](https://github.com/lbliii/furatena) is the docs platform your agent runs end to end: draft, publish, test, measure, and fix, with proof each step worked. [The first post](/posts/the-ir-is-the-product/) showed how Furatena keeps each page's structure in a Content IR and compiles the website, Markdown copies, llms.txt, search and catalog JSON, and MCP tools from one catalog. This post follows what an agent does with that catalog across the lifecycle, how each step reports its result, and what the search evals found when I measured them on large, multilingual docs.

## One catalog, five steps

The agent works through [MCP or the `fura` command line](https://github.com/lbliii/furatena/blob/main/docs/AGENT_WORKFLOWS.md), and each step has a command or tool that reports what it did:

- **Draft.** `fura author new` or the `author_create_draft` MCP tool creates a private draft. The agent writes the text.
- **Publish.** The agent previews what readers will see, marks the page public with `fura author publish`, and builds the site with `fura build`.
- **Test.** `fura check` checks content and links, and `fura evals` checks that the built site contains the pages and headings a set of questions expects.
- **Measure.** Search and coverage checks: `fura evals --baseline` compares check results before and after a change, and `fura docs-quality` finds undocumented features, stale pages and orphan pages.
- **Fix.** `fura impact` finds stale content, the agent previews an edit, applies it with `fura author edit` after confirmation, and validates the page again.

```figure
title: The loop an agent runs inside Furatena
steps:
  - [pen, "Draft and publish", "Create a private draft, preview it, publish it and build the site."]
  - [search, "Test and measure", "Check content and links, then compare search and coverage before and after a change."]
  - [check, "Fix and validate", "Find stale content, preview an edit, apply it after confirmation, and validate again."]
note: "Each step reports its result. No single command runs the whole loop."
```

There is no single command that runs the whole lifecycle. The agent moves from step to step, and each step leaves a result it can read.

## Writes that wait for permission

An agent that can edit documentation can also damage it, so I guard every write. Authoring tools are available only in an MCP session started with private access. Tools that change content default to a dry run, and a write requested without explicit confirmation comes back as an error. Remote MCP sessions deny sensitive authoring tools unless the request includes a valid privileged token.

Edits are tied to the version the agent read. To change an existing page, the agent must send back the source revision it received when it read the page. If the page changed in the meantime, Furatena returns the current revision and the agent has to reread, merge and retry. An edit is an exact-text replacement that the agent previews before it applies. Furatena records every tool call in an audit log with the actor, the tool, redacted inputs and the result.

These guards prove that each step worked. A dry run shows the change before it happens, the revision check shows that the page is still the one the agent read, and validation afterward shows whether the result holds.

## Testing and measuring without a paid model

The checks an agent runs are deterministic. `fura evals` runs repeatable agent checks through the MCP adapter, covering prose retrieval, private-content boundaries, version metadata and stale-impact reports. Because the checks don't depend on a model's judgment, the same site gives the same result twice, and a before-and-after comparison means something.

As an outside check, Furatena's own docs site is scored by AFDocs, an external audit. In its latest scoring run, on Dec 31, 2026, it gave the static export 96 and the live site at furatena.dev 100. I use that score as one external measurement of the published site, not as a product feature.

## Search that held up on small docs and slipped on large ones

Search is where measuring matters most, because an agent that gets a wrong page back may answer from it. Furatena's default search is a keyword-guarded hybrid ranking. It keeps deterministic keyword ordering whenever the query has lexical evidence, and falls back to semantic matches when it doesn't.

On Furatena's own known-answer dataset, that default looks excellent. The dataset has 6 retrieval cases and 1 negative case, and the default ranks every answer in the top 3, with a mean reciprocal rank of 1.0. Seven cases can't say much about a docs site with thousands of pages in several languages.

My unofficial Kubernetes documentation showcase measured a harder set. I imported the [Kubernetes docs](https://github.com/kubernetes/website), copyright The Kubernetes Authors (CC-BY-4.0 for docs, Apache-2.0 for code), as an independent test. The showcase is not affiliated with CNCF or Kubernetes, and it isn't deployed. Its retrieval eval ran 60 queries across English, Chinese, Japanese, Korean and Persian, locally on a Mac mini:

| Method | Recall@3, all 60 queries | Recall@3, non-English | False-hit rate on traps |
| --- | ---: | ---: | ---: |
| Keyword only | 0.35 | 0.389 | 0.75 |
| Built-in ONNX MiniLM alone | 0.21 | 0.250 | 0.08 |
| Keyword and MiniLM, blended | 0.48 | 0.500 | 0.08 |
| Keyword and E5-small, blended | 0.46 | 0.500 | 0.08 |

Keyword search found an expected page in the top 3 for about a third of the queries, and it returned a hit on 75% of the trap queries, such as "kubectl nintendo switch mario kart drift boost." The blended search raised recall@3 to 0.48 and cut the false-hit rate to 0.08. This is the same failure the [Orrery eval in the previous post](/posts/my-search-tests-passed-a-held-out-eval-disagreed/) found: a keyword ranking that rarely says nothing when nothing fits.

On Dec 31 I added the [optional embeddings](https://github.com/lbliii/furatena/pull/1020) behind that blend, available as `furatena[embeddings]`. They run two quantized multilingual models on the CPU and store vectors with each snapshot. They blend dense results with keyword search using reciprocal rank fusion, keep exact symbols and strong keyword hits first, and apply a confidence cutoff so off-topic queries return no match. The base install is unchanged, and Furatena's live search still uses the default ranking.

The same change added a repeatable retrieval eval across 240 queries on ten sites. In a local run of that eval, keyword-only search reached 76% top-3 and gave a confident wrong answer on 94% of the searches that should find nothing. Blending the small built-in model reached 80% top-3 and cut confident wrong answers to 18%.

## Search that got faster on big sites

An agent that measures a large site also waits on it, so search speed on big sites matters. On Dec 30, I changed Furatena to prepare local search weights during builds and reuse the default public access policy. In my local comparison, I measured full search requests per second with 24 clients: from 72.0 to 203.8 on the Kubernetes docs, about 2.8 times, and from 23.0 to 55.4 on the Datadog docs, about 2.4 times. The Kubernetes workload is 6,458 pages in 17 languages, and the Datadog workload is 20,532 pages in 5 languages.

On Dec 31, I made a [second speedup](https://github.com/lbliii/furatena/pull/1019). Search had kept a 4,096-entry cache of page leaves that never got a hit on the Kubernetes and Datadog corpora and caused lock contention under concurrent load. I removed that cache and cached route classification on each page. In separate local runs on a Mac mini, compared with the version before the fix on the same machine, Kubernetes search went from 76.76 to 283.08 requests per second, about 3.7 times, and Datadog from 21.19 to 84.24, about 4 times. These runs build on the first speedup and are separate measurements from it.

My release checks tell a stricter story. Every change to the main branch is compared with a fixed older version on hosted machines, and full search has to be at least 1.5 times as fast as that reference. In the latest run, on Dec 31, 2026, Kubernetes passed and Datadog failed: search went from 18.26 to 27.25 requests per second, just short of the required 1.5 times. The local Mac mini gains haven't yet carried through to the hosted Datadog check.

## What I learned

**Give every step a result the agent can read.** A lifecycle is only as trustworthy as the reports between its steps. Dry runs, revision checks, validation and before-and-after comparisons are what turn "the agent changed the docs" into "the agent showed the change worked."

**Guard writes with the version the agent read.** Confirmation stops an unapproved write, and the revision check stops an approved write to a page that changed underneath it.

**Small evals flatter search.** Seven known-answer cases gave a perfect score. Sixty queries across five languages on a large import showed keyword search missing most answers and returning traps.

**Keep local and hosted measurements apart.** The Mac mini runs and the hosted gates measure different machines against different baselines, and only the hosted check decides whether a release qualifies.

## What comes next

The next steps are getting the hosted Datadog check to pass and deciding whether the optional embeddings should join the default search path. The [last post in the series](/posts/drawing-a-reading-room-inside-a-host-i-dont-own/) moves from documents to interfaces: [MCPortal](https://github.com/lbliii/mcportal) draws a reading room inside an agent app its author doesn't own.
