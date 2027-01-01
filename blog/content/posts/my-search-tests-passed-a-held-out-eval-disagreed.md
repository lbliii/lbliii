---
type: blog
title: "My search tests passed. A held-out eval disagreed."
date: '2026-12-31'
draft: false
series:
  id: agent-interface
  name: "Build for the agent's interface"
  part: 2
  total: 4
tags:
- agents
- mcp
- search
- evals
- orrery
category: technology
description: "Orrery hands an agent a shortlist of MCP tools and lets the agent choose. A held-out eval showed that keyword search rarely said \"nothing\" when nothing fit, and that embeddings with a confidence cutoff could."
keywords:
- held-out evaluation
- retrieval
- embeddings
- tool discovery
params:
  author: lbliii
---

An agent that looks for a tool asks in its own words, and sometimes it asks for something no tool does. The search behind that question has to do two jobs: put the right tool near the top when one exists, and return nothing when none does. The second job is easy to forget, because a test suite written alongside the tools tends to ask only for tools that exist.

[In the first post](/posts/the-ir-is-the-product/), I described how I build compilers for interfaces: one source becomes one typed IR, and every surface is compiled from it. [Orrery](https://github.com/lbliii/orrery) is where an agent meets those surfaces. It is a catalog and name service for MCP tools, and its search returns a shortlist for the agent to choose from. This post is about how I built a held-out eval with my agents, what it exposed about that shortlist, and what an optional embedding retriever did about it in the eval.

## The agent chooses, so the shortlist has to be honest

Orrery calls each catalog entry a Star. An agent describes a task, and `gaze_match` returns a bounded shortlist of Stars with names, descriptions and prices. Once the agent picks a name, `resolve_name` locks it to an exact endpoint, version, digest, key and price, and the agent calls the publisher directly.

I made the agent the one who chooses on purpose. I had tried a local skill router that picked the skill for the agent, and its routes were often rejected, its catalogs collided, and its optional verification went unused. So I [split the roles between them](https://github.com/lbliii/orrery/blob/main/docs/adr/0005-discovery-and-dual-trust.md): the agent is the semantic router, and Orrery is the shelf and the name service. Any retrieval aid in Orrery returns candidates only, never a single answer.

That division puts a specific burden on the shortlist. If the agent is the one deciding, the list it reads should contain the right candidate when there is one, and it should be empty when there isn't. A shortlist full of unrelated Stars invites the agent to pick one of them.

## The tests that passed

Keyword search ranks Stars by token overlap. Each query token adds points when it appears in a Star's name, description or agent card, and a few hand-written boosts favor common vocabularies such as "pdf", "time" and "ship". Any Star with a score above zero can appear in the shortlist, which holds up to 20 results by default.

The ranking had tests. My versioned fixture suite holds 94 intents: 86 positive ones that check an expected Star appears in the top 3, and 8 negative ones. On a local run on Dec 31, 79 of the 86 positive intents passed. That looked healthy.

The negative fixtures hid the problem in their own rule. A negative intent passes as long as no Star scores strongly against it, so a weak, unrelated hit still passes. The suite checked that search didn't confidently match the wrong tool. It never checked that search returned nothing.

## A held-out set with searches that should find nothing

I built a [held-out eval](https://github.com/lbliii/orrery/pull/658) with my agents and added it to Orrery on Dec 31. The set has 300 searches, and none of them overlap with the older fixture files:

- **200 paraphrases** across all 49 public entries, such as "lock down our definition of done before engineers start coding," which should find `orrery/acceptance-bind`.
- **60 out-of-domain searches**, such as "bake sourdough bread hydration ratio calculator."
- **40 lexical traps** that share words with catalog entries but should return nothing, such as "bind a spiral notebook at a local print shop" and "seal a wooden deck with waterproof stain."

Each of the 100 negative searches expects an empty result, so a retriever fails one whenever it returns any hit at all. My eval harness reports recall at 1, 3 and 5, mean reciprocal rank, and the false-hit rate on the negatives.

## What the held-out eval found

The question was whether search could both find the right Star and stay silent when nothing fit. Here is what keyword search, the default, did on the held-out set, next to the embedding retriever.

| Retriever | Recall@3 on 200 paraphrases | False hits on 100 negatives |
| --- | ---: | ---: |
| Keyword search (default) | 95.0% (190/200) | 83.0% (83/100) |
| Embeddings, cutoff 0.58 | 96.0% (192/200) | 3.0% (3/100) |
| Embeddings, cutoff 0.60 (default) | 93.5% (187/200) | 0.0% (0/100) |

```figure
title: False hits on 100 held-out searches that should return nothing
bars:
  - ["Keyword search (default)", 83]
  - ["Embeddings, cutoff 0.58", 3]
  - ["Embeddings, cutoff 0.60", 0]
unit: "%"
note: "Offline eval on the held-out set of 300 searches. Embeddings measured with local Ollama nomic-embed-text. Embeddings are optional and off in production."
```

Keyword search found the right tool well. It put an expected Star in the top 3 for 190 of the 200 paraphrases. But on 83 of the 100 searches that should have found nothing, it returned at least one hit.

The traps show why. With keyword search, "bind a spiral notebook at a local print shop" returns `orrery/acceptance-bind`, `orrery/manifest-bind` and `orrery/decision-bind`, and "seal a wooden deck with waterproof stain" returns `orrery/acceptance-bind` first. The shared word "bind" or "seal" is enough to score above zero, and a score above zero is enough to appear. The out-of-domain searches fail the same way: "bake sourdough bread hydration ratio calculator" returns three migration Stars.

This is the failure the fixture suite couldn't see. Its 8 negative intents were allowed to return weak hits, and the held-out set counted every hit.

## Embeddings with a confidence cutoff

The same change added an optional embedding retriever for OpenAI-compatible endpoints. It embeds the query and each Star, ranks Stars by cosine similarity, and drops every Star below a confidence cutoff. The cutoff is what lets it return nothing: if no Star clears the bar, the shortlist is empty. Like every retrieval aid in Orrery, it returns candidates only.

I measured it with local Ollama `nomic-embed-text`. At a cutoff of 0.58, embeddings reached 96.0% recall@3 and returned a false hit on 3 of the 100 negatives. At the default cutoff of 0.60, recall@3 was 93.5% (187/200) and false hits fell to 0. The default favors rejecting unrelated searches, at the cost of a slightly lower recall@3 than keyword search.

That is a real tradeoff, and the default cutoff picks the side that keeps the shortlist honest. Moving from 0.58 to 0.60 costs five paraphrases out of 200 and removes the last three false hits. For a catalog where the agent makes the final choice, an empty list is a clearer signal than a list of near misses.

These are offline eval results only. Keyword search remains my default. Embeddings have to be turned on explicitly, and they stay off in production until I choose an embeddings service.

## What I learned

**Negative cases are a hidden prerequisite for search.** A suite made of questions with answers measures whether the answer is found. It says nothing about what happens when there is no answer. Adding searches that should return nothing changed what I knew about my own ranking.

**Write the rule for negatives as strictly as the behavior you want.** The fixture suite had negative intents, but its rule allowed weak hits. The held-out set asked for an empty result, and that stricter rule is what exposed the 83%.

**Keep held-out sets apart from the tests that tune the code.** I added the fixture intents alongside the Stars, as each new Star shipped. I built the held-out set separately, and it doesn't overlap with the fixtures, so it could disagree with them.

**A cutoff is a design choice, not a detail.** The two cutoffs in the eval trade recall for silence. Which one is right depends on who reads the shortlist and what a wrong hit costs them.

## What comes next

I haven't measured whether agents pick the right Star from a shortlist, which is the other half of letting the agent choose. The next step for retrieval is choosing an embeddings service before anything changes in production.

The same lesson about what search returns when nothing fits comes back in the [next post](/posts/furatena-giving-an-agent-the-whole-documentation-lifecycle/). [Furatena](https://github.com/lbliii/furatena) is the docs platform your agent runs end to end, and its search evals ask the same question of documentation.
