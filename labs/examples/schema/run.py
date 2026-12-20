# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["milo-cli==0.5.1","jsonschema>=4.23,<5"]
# ///

import json
from jsonschema import Draft202012Validator
from milo.mcp import list_tools
from app import cli

tool = next(t for t in list_tools(cli) if t["name"] == "greet")
schema = tool["inputSchema"]
print(json.dumps(schema, indent=2))
assert schema["type"] == "object"
Draft202012Validator.check_schema(schema)
validator = Draft202012Validator(schema)
assert validator.is_valid({"name": "Ada", "loud": True})
assert not validator.is_valid({"name": "Ada", "loud": "true"})
assert not validator.is_valid({})
