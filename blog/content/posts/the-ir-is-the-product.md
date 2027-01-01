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

Milo compiles instead. When a command is registered, `make_command_def` builds a `CommandDef`, a frozen record that holds the name, the description, the handler and a JSON Schema generated from the function ([`src/milo/command_defs.py`](https://github.com/lbliii/milo-cli/blob/main/src/milo/command_defs.py)). That record is Milo's IR. `function_to_schema` reads the signature and type hints, marks parameters without defaults as required, copies JSON-serializable defaults, and takes each parameter's description from the docstring ([`src/milo/schema.py`](https://github.com/lbliii/milo-cli/blob/main/src/milo/schema.py)).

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

The CLI is compiled from the same schema. `_add_arguments_from_schema` builds the argparse flags from the schema stored on the command ([`src/milo/commands.py`](https://github.com/lbliii/milo-cli/blob/main/src/milo/commands.py)), so the CLI and the tool schema start from the same definition. The llms.txt entry lists the same parameters, defaults and descriptions ([`src/milo/llms.py`](https://github.com/lbliii/milo-cli/blob/main/src/milo/llms.py)).

Each surface still gets the shape its reader needs. The terminal can render a result as plain text, a table or JSON, while MCP returns text and, for structured results, `structuredContent` ([`src/milo/mcp.py`](https://github.com/lbliii/milo-cli/blob/main/src/milo/mcp.py)). Arguments are checked against the published schema before the function runs. A `greet` call without a name returns an error that names the argument, suggests "Provide 'name'.", and includes the tool's input schema, so the agent can repair its next call.

## The surfaces drifted once

A project-wide bug bash in May 2026 found that the surfaces had drifted anyway. The pull request that fixed it says CLI invocation, programmatic calls, MCP dispatch, schema emission and docs examples "were each exercising slightly different assumptions," including drift between the schema and the CLI for required flags and typed `Literal` parameters ([milo-cli PR #65](https://github.com/lbliii/milo-cli/pull/65)). The fix kept the schema as the single source of truth and corrected how it was derived, rather than adding another validation layer. `milo verify` checks the assembled command across its surfaces before anyone registers it, from imports to a real MCP handshake with a subprocess ([`src/milo/verify.py`](https://github.com/lbliii/milo-cli/blob/main/src/milo/verify.py)).

## The same shape in documentation

[Furatena](https://github.com/lbliii/furatena) applies the compiler idea to docs. Patitas parses each Markdown page into a tree, and Furatena extracts a `ContentIR`: the page's headings, links and directives, stored on a `DocNode`, the catalog's record for one indexed page ([`src/furatena/catalog/models.py`](https://github.com/lbliii/furatena/blob/main/src/furatena/catalog/models.py)). The catalog graph connects those nodes through edges, backlinks and search chunks ([`docs/DUAL_IR.md`](https://github.com/lbliii/furatena/blob/main/docs/DUAL_IR.md)).

From that catalog, one build produces the website for people, a Markdown copy of each page at addresses like `/docs/page.md` ([`docs/ROUTES.md`](https://github.com/lbliii/furatena/blob/main/docs/ROUTES.md)), llms.txt, `search.json` and `catalog.json` ([`src/furatena/catalog/export.py`](https://github.com/lbliii/furatena/blob/main/src/furatena/catalog/export.py)), and an MCP server whose tools read the catalog's nodes ([`src/furatena/catalog/mcp.py`](https://github.com/lbliii/furatena/blob/main/src/furatena/catalog/mcp.py)).

Furatena learned this the same way. Its delivery history records the earlier design: parsing went straight to HTML and the syntax tree was discarded, and the table of contents and link graph were built with regular expressions ([`docs/DUAL_IR.md`](https://github.com/lbliii/furatena/blob/main/docs/DUAL_IR.md)). Wave 10 kept the tree as a Content IR, and the goal in its own words was to "stop throwing away structure at index time" ([`docs/ROADMAP_HISTORY.md`](https://github.com/lbliii/furatena/blob/main/docs/ROADMAP_HISTORY.md)).

## The same shape in pages

[Plume](https://github.com/lbliii/plume) builds web pages from single `.plume` files. Its parser produces a `PlumeDocument`, which the code describes as "the typed structure a .plume file parses into" ([`src/plume/model.py`](https://github.com/lbliii/plume/blob/master/src/plume/model.py)). The document holds the page's metadata, its typed data declarations, its interactions and its layout.

From that document, Plume renders HTML for the whole page, the full document or one named block ([`src/plume/page.py`](https://github.com/lbliii/plume/blob/master/src/plume/page.py)). It also produces a machine-readable contract for editors through `plume describe`, which reports the page's typed data, records, blocks and actions as JSON ([`src/plume/describe.py`](https://github.com/lbliii/plume/blob/master/src/plume/describe.py)). Its review command renders pages before and after an edit and lists the URLs that changed, so an author sees the reach of a change before publishing ([`docs/architecture-guide.md`](https://github.com/lbliii/plume/blob/master/docs/architecture-guide.md)).

## The lesson

When several surfaces must agree, don't keep them in sync. Compile them. Put the meaning of the tool, the page or the document in one typed representation, and treat every interface as an output of it. A new surface then becomes a new compiler back end, and a fix to the contract reaches every reader at once.

## What comes next

The next three posts follow the same idea into three projects.

- **Orrery:** how a catalog of MCP tools learns, from a held-out eval, when to return nothing.
- **Furatena:** how an agent drafts, publishes, tests, measures and fixes documentation inside one system.
- **MCPortal:** how a tool draws an interface inside an agent app its author doesn't own.
