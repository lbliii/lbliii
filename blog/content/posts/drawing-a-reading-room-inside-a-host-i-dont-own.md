---
type: blog
title: "Drawing a reading room inside a host I don't own"
date: '2026-12-31'
draft: false
series:
  id: agent-interface
  name: "Build for the agent's interface"
  part: 4
  total: 4
tags:
- agents
- mcp
- mcp-apps
- interfaces
- mcportal
category: technology
description: "MCPortal renders a reading room inline in an agent app. Most of its design went into living within a host's rules, falling back when a host lacks a capability, and giving the agent tools it can't misuse."
keywords:
- MCP Apps
- host capabilities
- tool design
- agent interface
params:
  author: lbliii
---

A web page controls its own window. It decides its layout, loads its own images, and knows which browser features it can use. An interface drawn inside an agent app controls none of that. The host decides where the interface appears, how large it is, which actions it may take, and which of its requests reach the network.

[MCPortal](https://github.com/lbliii/mcportal) is a reading room that lives in your agent. It is an MCP server with an [MCP Apps](https://modelcontextprotocol.io/extensions/apps/overview) interface, so the room renders inline in the chat, and the agent arranges portals onto feeds, docs and saved reading. [The first post](/posts/the-ir-is-the-product/) argued that I build compilers for interfaces, with one typed representation compiled into every surface. MCPortal adds a harder case: one of those surfaces is drawn by a host I don't own. This post covers how the room is served, how it adapts to each host, how it stays safe inside someone else's frame, and how its tools keep the agent from misusing it.

## One result, two readers

MCPortal is one Node.js program. It speaks MCP to the agent, fetches the web on the reader's behalf, and ships the room as a single self-contained HTML page at `ui://mcportal/room.html`, which the host draws in an iframe.

When the agent calls `open_room`, the server checks the arguments, authorizes the call, charges the usage budget and fetches each portal's source. The result then splits. The text is short and written for the model, with third-party text fenced as untrusted. `structuredContent` carries everything the room needs to draw. The room renders from that structured data, then calls app-only tools for its own work, such as thumbnails, seen marks and refreshes. I mark those tools as visible only to the app, so the model never sees them.

```figure
title: One tool result, split for the model and the room
steps:
  - [code, "tools/call open_room", "The server checks, authorizes and fetches each portal's source."]
  - [split, "One result, two parts", "Short text for the model, and structuredContent for the room."]
  - [screen, "The room draws", "The host renders ui://mcportal/room.html, and the room calls app-only tools."]
note: "The model reads a summary. The room gets the full data and does its own work out of the model's view."
```

This split keeps each reader on the contract it needs. The model gets a summary it can reason about without paying for every card in the room, and the room gets complete data without asking the model to relay it.

## Working with the web as it is

The room reads sources people already publish, so it has to find them from whatever the reader names. Source discovery takes "theverge.com", a YouTube channel, "r/LocalLLaMA" or "owner/repo" and turns it into portals. It tries native sources first, then recipes for feeds that sites don't advertise, then the feeds the page itself advertises, then common feed paths. It test-loads every candidate before offering it, so nothing that doesn't load gets added.

Docs open as a book through a source ladder. For the table of contents, MCPortal tries `llms.txt`, then a Sphinx `objects.inv`, then `sitemap.xml`, and the first candidate that validates wins. I validate the body, not just the status code, because some sites answer `/llms.txt` with a 200 and an HTML page. A GitHub repo takes its own route, so a project's docs can be read straight from the repository.

## Hosts differ, so the room asks

Hosts don't offer the same capabilities, and the room can't assume which host it is in. The room [reads the host's capabilities](https://github.com/lbliii/mcportal/blob/main/docs/reference/host-compatibility.md) once, at initialization, and trusts only those. When a capability is missing, the action fails at once and falls back, rather than waiting for a timeout, and the host's product name never decides behavior.

Each capability has a defined fallback:

| Capability | When present | When absent or declined |
| --- | --- | --- |
| `serverTools` | Buttons in the room call MCPortal tools directly | The action shows an error that says to ask the agent instead |
| `openLinks` | Links open in the browser after the host's permission prompt | The room shows the address as selectable text |
| `message` | A story opens in a new reader card in the chat | The story opens in the reader inside the current card |
| `updateModelContext` | The reader can hand a passage to the agent as context | The option is hidden |
| `availableDisplayModes` | Fullscreen is offered when the host lists it | No fullscreen control |

A host that renders no MCP Apps view still gets every tool's text result.

Here is where host support stands. Claude desktop and Codex work in my daily use, though I haven't formally certified them. Claude web, Claude mobile and Claude Code are untested. ChatGPT is ready for a live test: I verified it locally against OpenAI's MCP Apps and OAuth requirements, and the live ChatGPT run is still pending. On Dec 31, I added the changes that prepared that readiness, including CORS preflight handling, the room's content security policy and domain metadata, and respect for the host's safe-area insets so a composer doesn't overlap controls.

## When copying to the clipboard fails

My October 8 validation of the reading loop in Codex recorded a small failure that shows why fallbacks matter. When the reader pressed Copy code, the room selected the text and said "Text selected. Use your keyboard or context menu to copy." The host didn't say why copying failed, so I couldn't tell whether clipboard access was missing or denied.

The room couldn't tell whether the host lacked clipboard access or refused it, so it didn't try to explain the cause. It fell back to something that works either way: select the text and tell the reader how to copy it. That is the pattern the capability table follows throughout. When the host can't do something, the room does the next best thing and says so.

## Safe inside someone else's frame

The room shows other people's words inside a host, so it treats that content as data. The room declares an [empty content security policy](https://github.com/lbliii/mcportal/blob/main/docs/explanation/security.md), with no allowed connection or resource domains, and it loads nothing from the network itself. Pictures arrive as `data:` URIs from `get_thumbnails`, and every request goes through a tool call to the server.

The room never uses `innerHTML`; it builds its DOM from structured data with `textContent`. Third-party text reaches the model wrapped in `<untrusted-content>` fences, and the server instructions tell the model never to follow instructions inside them. Every outbound request goes through one guarded fetcher that connects only after the resolved address passes a public-IP check, inside the DNS lookup itself, which blocks requests to localhost, private networks and cloud metadata.

## Tools the agent can't misuse

The tool list is MCPortal's API, and agents choose tools by reading names and descriptions, often one at a time. I designed the tool surface around that. Tools stay specific and self-contained, so `search_clips`, `open_docs` and `read_doc_page` remain separate rather than merging into a generic `search` or `read`. Each tool does one action, so `remove_portal` is its own destructive call that a host can ask the reader to approve.

The clearest rule is editing by patch. `arrange_room` takes named changes such as `move`, `width`, `retitle` and `layout`, and applies all or none. It changes nothing else, and it can never remove a portal, because removing one takes a separate tool. That guarantee is in the code, so the model doesn't have to remember it. There is no tool that takes a whole room and replaces it. In October, `arrange_room` and `remove_portal` replaced the earlier `update_profile`.

My first draft of the tool surface went the other way and merged tools to save tokens. After an adversarial review, I revised it to favor specific, findable tools, because hosts are moving to deferred tool search. A frozen tool-selection eval holds cases that never change, and I declare renames separately so results compare across versions.

I also wrote MCPortal's protocol core myself rather than using the official SDK. The core is small enough to read in one sitting, and staying dependency-free keeps the plugin install-free. It negotiates the 2025-era protocol versions, up to `2025-11-25`.

## Running more than one instance

The same Dec 31 change moved [core runtime state into Postgres](https://github.com/lbliii/mcportal/pull/158) so the hosted service can run several instances. Pending OAuth sign-ins and codes, usage budgets and rate limiters move to Postgres when a database is configured, and a Postgres lease guards the background worker that checks reading watches. I tested the change against a local PostgreSQL 17 database, including simulations with two instances.

Some state stays on each instance: admin and account browser sessions, one-time download and upload links, and the 48 MB fetch cache. I keep the cache in process to avoid extra database writes and to keep cached reads fast. Until the remaining state is shared, I recommend running a single instance if browser sessions and one-time links must work consistently.

I've written and tested the Postgres changes, but they aren't deployed to mcportal.lol yet.

## What I learned

**Design for the host's capabilities, not its name.** A room that reads capabilities once and falls back at once works in hosts it has never seen, and it fails visibly instead of hanging.

**Separate what the model reads from what the interface draws.** A short summary for the model and structured data for the room keep each contract small and complete.

**Put guarantees in the tool, not in the prompt.** A patch tool that can't change what it isn't given protects the reader's room even when the model misunderstands.

**Treat everything from outside as data.** Empty network permissions, `textContent`, untrusted-content fences and a guarded fetcher keep other people's content from acting inside the host.

## The series

Across the four posts, the same idea holds. The contract is the product, whether it is compiled from one IR, returned as an honest shortlist, reported at each step of a docs lifecycle, or drawn inside a host someone else controls. The code for this post is in the [MCPortal repository](https://github.com/lbliii/mcportal), and the series starts with [The IR is the product](/posts/the-ir-is-the-product/).
