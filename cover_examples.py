"""Capture both states of each homepage example with the installed libraries."""

import inspect
import json
from html import escape

import patitas
from kida import Environment
from milo import CLI
from milo.llms import generate_llms_txt
from milo.mcp import list_tools


def greet(name: str) -> str:
    return f"Hello, {name}!"


def renamed(recipient: str) -> str:
    return f"Hello, {recipient}!"


def highlight(text, token):
    """Only the highlight markup is trusted, even when showing HTML or Kida."""
    marked = f"<mark>{escape(token)}</mark>".join(escape(s) for s in text.split(token))
    # Preserve literal template expressions through the outer page compiler.
    return marked.replace("{", "&#123;")


def milo(handler):
    cli = CLI(name="app", version="1.0", description="Say hello")
    cli.command("greet", description="Return a greeting")(handler)
    (param,) = inspect.signature(handler).parameters
    (tool,) = list_tools(cli)
    properties = tool["inputSchema"]["properties"]
    flag = "--" + param
    line = next(
        line.strip().removeprefix("- ")
        for line in generate_llms_txt(cli).splitlines()
        if f"`{flag}`" in line
    )
    return {
        "Python": f"def greet{inspect.signature(handler)}",
        "Terminal": f"app greet {flag} Ada",
        "MCP properties": json.dumps(properties),
        "llms.txt": line,
    }, param


def kida(byline):
    source = "<h1>{{ page.title }}</h1>"
    if byline:
        source += "\n<p>{{ author.name }}</p>"
    template = Environment().from_string(source)
    return {
        "Template": source,
        "Required inputs": ", ".join(sorted(template.required_context())),
        "HTML": template.render(page={"title": "Field notes"}, author={"name": "LB"}),
    }, "author"


def markdown(fenced):
    sample = "## Install"
    source = "# Guide\n\n" + (f"```\n{sample}\n```" if fenced else sample)
    nodes = patitas.parse(source).children
    return {
        "Markdown": source,
        "Block types": " → ".join(type(node).__name__ for node in nodes),
        "Contents": ", ".join(
            patitas.extract_text(node) for node in nodes if isinstance(node, patitas.Heading)
        ),
    }, "Install"


def examples():
    for before, after in [
        (milo(greet), milo(renamed)),
        (kida(False), kida(True)),
        (markdown(False), markdown(True)),
    ]:
        first, key = before
        second, replacement = after
        yield [
            (label, highlight(value, key), highlight(second[label], replacement))
            for label, value in first.items()
        ]
