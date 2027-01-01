---
title: Python web frameworks, MCP servers and documentation tools
description: Trace a published example with Kekkei, explore Python web frameworks and documentation tools, or find an MCP server.
---
Looking for a fix? [Troubleshoot a Python docs build](/python-docs-troubleshooting/) or [trace a Python web request](/python-web-troubleshooting/).

## AI & docs for agents

- [Kekkei](https://github.com/lbliii/kekkei) I built Kekkei in Blood to trace [an example in `llms.txt`](/posts/where-did-this-example-come-from/) back to its source. One edit changed 16 HTML pages. On 15 of them, only the search index URL changed. [Try the offline demo](https://github.com/lbliii/kekkei#try-it-offline) or [read the experiment](/posts/why-did-a-capital-n-change-16-pages/).
- [Orrery](https://github.com/lbliii/orrery) A catalog of MCP tools at [orrery.lol](https://orrery.lol/). Agents can search by task, compare prices, and call a tool directly. [Follow a World Time call](https://orrery.lol/how-it-works) to see how a signed receipt lets you check who signed a result and whether it changed.
- [MCPortal](https://github.com/lbliii/mcportal) An MCP server with an MCP Apps UI ([mcportal.lol](https://mcportal.lol), hosted at [mcportal.lol/mcp](https://mcportal.lol/mcp)) that renders inline in Claude, Codex, and other MCP hosts. Opens GitHub repos, docs sites, and `llms.txt` inside the chat, with sharing, following, and Railway self-hosting.
- [Furatena](https://github.com/lbliii/furatena) A Python docs-for-agents publisher. One build produces human-browsable pages, clean Markdown copies for tools, `search.json`, and `catalog.json`, with MCP agent workflows, RBAC editions, and a Railway template. Powers this site plus Kida, Rosettes, and Milo.
- [Plume](https://github.com/lbliii/plume) A typed single-file page format ([`plume-pages`](https://pypi.org/project/plume-pages/) on PyPI) that keeps data, Kida layout, and interactions together. `plume check` validates data before rendering; `plume review` traces an edit to the routes it changes.
- [Showrun](https://github.com/lbliii/showrun) Turn an agent’s run into a walkthrough another person can watch and learn from.
- [Pidge](https://github.com/lbliii/pidge) Mail, a calendar, and a wall of notes for an agent.

## The Python stack

[Explore the Bengal Project roadmap](/stack/) to see how these tools fit together.

- [Pounce](https://github.com/lbliii/pounce) An ASGI server built around free-threaded Python.
- [Chirp](https://github.com/lbliii/chirp) A web framework that sends HTML over the wire.
- [Perch](https://github.com/lbliii/chirp/tree/main/desktop) Chirp’s macOS toolkit, packaged separately in the same repository.
- [Kida](https://github.com/lbliii/kida) A template engine that understands the structure of a page.
- [Patitas](https://github.com/lbliii/patitas) A Markdown parser that turns a document into a typed tree.
- [Rosettes](https://github.com/lbliii/rosettes) Syntax highlighting for the code examples in those documents.
- [Milo](https://github.com/lbliii/milo-cli) A library for building command-line tools.
- [Zoomies](https://github.com/lbliii/zoomies) QUIC and HTTP/3 protocol logic independent of network I/O.
- [Bengal](https://github.com/lbliii/bengal) A static site generator and the original home of this blog.

## Side projects

- [Elbysodic](https://github.com/lbliii/elbysodic) A forum for people who write stories together.
- [lbeezr](https://lbeezr.com/) My independent game studio building arcade games for iPhone and iPad with SwiftUI and SpriteKit, including [Tumble Trek](https://lbeezr.com/games/tumbletrek/) and [Jelly Jaunt](https://lbeezr.com/games/jellyjaunt/).
- [Sunwell](https://github.com/lbliii/sunwell-old) My coding workbench for Mac uses Perch’s Swift host. This link opens an earlier public version of Sunwell.
- [Ambiance Studio](https://github.com/lbliii/ambiance-studio) A workshop for turning layers of painted scenery into ambient films.
- [TellyQ](https://github.com/lbliii/tellyq) A personal TV programmer for deciding what comes on next.
- [MiloDocs](https://github.com/lbliii/milodocs) A Hugo theme I built for technical writers and documentation engineers.
- [EmdashCSS](https://github.com/lbliii/emdashCSS) A CSS framework built around composable traits.
- [Text RPG Forum](https://github.com/lbliii/Text-RPG-Forum) An earlier exploration of collaborative storytelling.

## Built with Chirp

[Workspace Core](https://github.com/lbliii/chirp-workspace-core) · [Space](https://github.com/lbliii/chirp-space) · [Board](https://github.com/lbliii/chirp-board) · [Forum](https://github.com/lbliii/chirp-forum) · [Queue](https://github.com/lbliii/chirp-queue) · [Waitlist](https://github.com/lbliii/chirp-waitlist) · [Paste](https://github.com/lbliii/chirp-paste) · [Formbox](https://github.com/lbliii/chirp-formbox) · [Links](https://github.com/lbliii/chirp-links) · [Status](https://github.com/lbliii/chirp-status) · [Changelog](https://github.com/lbliii/chirp-changelog) · [Hookbox](https://github.com/lbliii/chirp-hookbox) · [Feedback Board](https://github.com/lbliii/chirp-feedback-board) · [Railway catalog](https://github.com/lbliii/chirp-railway-catalog)

[All public repositories on GitHub](https://github.com/lbliii?tab=repositories)

[Try the Python tools and examples](/python-developer-tools/) or [inspect the benchmark data](/python-benchmarks/).
