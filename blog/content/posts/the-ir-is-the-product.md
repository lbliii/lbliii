---
type: blog
title: "The IR is the product"
date: '2026-12-31'
draft: false
series:
  id: agent-interface
  name: "Build for the agent's interface"
  part: 1
  total: 4
tags:
- agents
- mcp
- architecture
- compilers
- milo
category: technology
description: "Agents now run their own loop, so the job is the contract they call. I build that contract like a compiler: one source, one typed IR, every surface an output."
keywords:
- intermediate representation
- agent interface
- MCP tools
params:
  author: lbliii
---

An agent that calls your tool needs a contract: what the tool does, what it accepts, and what it returns. Most tools now serve that contract to more than one reader. A person runs the command in a terminal, an agent calls it over MCP, and another agent finds it in an llms.txt file. Each reader needs the same truth in a different shape.

I build compilers for interfaces. One source becomes one typed intermediate representation, or IR, and that IR compiles into every surface, for people and for agents. The IR is the product, and the surfaces are its outputs. That is why my stack doesn't need an agent framework to connect them.

## The loop moved to the agent

Frameworks like LangChain earned their place when the application owned the loop. It found documents, wrote the prompt, called the model and decided what to do next. I used those SDKs for many years, and I used LangChain to build a RAG chat at Pachyderm.

Now the agent usually arrives with its own loop. A coding agent plans, picks a tool, calls it and reads the result over a command line, an MCP server or a JSON response. The orchestration moved into the agent, and what remains on my side is the contract. A contract written separately for each surface can drift. A contract compiled from one IR has one place to stay right.

## One function, one command record

[Milo](https://github.com/lbliii/milo-cli) is the clearest example. One typed Python function becomes a CLI command, an MCP tool and an llms.txt entry.

```python
from milo import CLI

cli = CLI(name="greet", description="Say hello", version="1.0")

@cli.command("greet", description="Return a greeting")
def greet(name: str, loud: bool = False) -> str:
    """Greet someone by name.

    Args:
        name: The person to greet.
        loud: If true, SHOUT.
    """
    message = f"Hello, {name}!"
    return message.upper() if loud else message
```

The obvious alternative is to write an MCP server beside an existing CLI, and it works on the first day. Then one side gains a default, a constraint or a renamed option, and the other falls behind. Both still run, but they no longer describe the same tool.

Milo compiles instead. When I register a command, Milo reads the function once and builds a [`CommandDef`](https://github.com/lbliii/milo-cli/blob/main/src/milo/command_defs.py): a frozen record of the name, the description, the handler and a JSON Schema. That record is the IR. The schema comes straight from the signature. Type hints become types, parameters without defaults become required, defaults carry over, and each parameter's description comes from the docstring. Nothing about the interface is written twice.

```figure
title: From one source to every surface
steps:
  - [code, "One source", "A typed function, a Markdown page or a .plume file."]
  - [list, "One typed IR", "CommandDef, DocNode with its ContentIR, or PlumeDocument."]
  - [split, "Every surface", "CLI, website, MCP tools, llms.txt and JSON for agents."]
note: "The IR is the product. Each surface is compiled from it."
```

Here is the MCP tool that Milo lists for `greet`, taken from a local run:

```json
{
  "name": "greet",
  "description": "Return a greeting",
  "inputSchema": {
    "type": "object",
    "properties": {
      "name": {"type": "string", "description": "The person to greet."},
      "loud": {"type": "boolean", "description": "If true, SHOUT.", "default": false}
    },
    "required": ["name"]
  },
  "title": "Greet someone by name",
  "outputSchema": {"type": "string"}
}
```

The CLI compiles from that same schema. Milo builds the argparse flags from the record, not from a second declaration, so a flag and a tool argument start from one definition. The llms.txt entry lists the same parameters, defaults and descriptions.

Each surface still gets the shape its reader wants. In a terminal, a result renders as text, a table or JSON. Over MCP, it comes back as text plus `structuredContent` when the result is structured. Arguments are checked against the published schema before the function runs, so a `greet` call without a name fails with an error that names the missing argument, suggests "Provide 'name'.", and hands back the input schema. The agent has everything it needs to fix its next call.

## The surfaces drifted once

In May 2026 I ran a bug bash across the project and found the surfaces had drifted anyway. CLI calls, direct calls, MCP dispatch, schema generation and the docs examples were each making slightly different assumptions, and required flags and `Literal` parameters no longer matched between the schema and the CLI. I didn't add another validation layer to paper over it. I made the schema the single source of truth again and fixed how it was derived ([the fix](https://github.com/lbliii/milo-cli/pull/65)). Now `milo verify` checks a command across every surface before anyone registers it, from a clean import to a real MCP handshake with a subprocess.

## The same shape in documentation

[Furatena](https://github.com/lbliii/furatena) applies the same idea to documentation. Patitas parses each Markdown page into a syntax tree, and Furatena keeps what matters from it, the headings, links and directives, as a `ContentIR` on a `DocNode`, one record per page. Those records form a catalog graph, with edges, backlinks and search chunks between them.

One build compiles that catalog into every surface: the website for people, a Markdown copy of each page at addresses like `/docs/page.md`, llms.txt, `search.json`, `catalog.json`, and an MCP server whose tools read the same records.

I learned this one the hard way too. Furatena's first design parsed Markdown straight to HTML and threw the syntax tree away, then rebuilt the table of contents and the link graph with regular expressions over the output. So I stopped throwing structure away at index time and kept the tree as the IR.

## The same shape in pages

[Plume](https://github.com/lbliii/plume) builds web pages from single `.plume` files. Plume parses each file into a typed `PlumeDocument` that holds the page's metadata, its typed data, its interactions and its layout.

From that document, Plume renders HTML for a whole page or one named block. `plume describe` compiles the same document into a JSON contract that lists the page's data, records, blocks and actions, so an agent editing the page knows exactly what it can touch. Its review command renders the site before and after an edit and lists every URL that changed, so the author sees the reach of a change before it ships.

## The lesson

When several surfaces must agree, don't keep them in sync. Compile them. Put the meaning of the tool, the page or the document in one typed representation, and treat every interface as an output of it. A new surface then becomes a new compiler back end, and a fix to the contract reaches every reader at once.

## What comes next

The next three posts follow the same idea into three projects.

- **[Orrery](/posts/my-search-tests-passed-a-held-out-eval-disagreed/):** how a catalog of MCP tools learns, from a held-out eval, when to return nothing.
- **[Furatena](/posts/furatena-giving-an-agent-the-whole-documentation-lifecycle/):** how an agent drafts, publishes, tests, measures and fixes documentation inside one system.
- **[MCPortal](/posts/drawing-a-reading-room-inside-a-host-i-dont-own/):** how a tool draws an interface inside an agent app its author doesn't own.
