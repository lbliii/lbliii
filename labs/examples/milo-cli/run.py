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
