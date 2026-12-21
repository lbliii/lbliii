# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["milo-cli==0.5.1"]
# ///
import json
from app import cli
from milo.mcp import list_tools

tool = next(t for t in list_tools(cli) if t["name"] == "greet")
print(json.dumps(tool["inputSchema"], indent=2))
assert tool["inputSchema"]["required"] == ["name"]
assert tool["inputSchema"]["properties"]["loud"]["default"] is False

# Run the old command shape through the same discovery API.
from milo import CLI

old = CLI(name="greeter", description="Greeting commands")


@old.command("greet", description="Return a greeting")
def greet(name: str) -> str:
    return f"Hello, {name}!"


before = next(t for t in list_tools(old) if t["name"] == "greet")["inputSchema"]
assert before["required"] == ["name"]
assert set(before["properties"]) == {"name"}
assert set(tool["inputSchema"]["properties"]) == {"name", "loud"}
print("Old schema:", sorted(before["properties"]))
print("After adding loud:", sorted(tool["inputSchema"]["properties"]))
