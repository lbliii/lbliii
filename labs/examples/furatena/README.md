# Trace a Furatena documentation index

[Try the llms.txt checker](https://lbliii.github.io/lbliii/llms-txt-checker/). Paste the index and examine the resolved destinations before requesting any URLs.

Run `uv run --python 3.14t --script run.py` from this folder. The script builds a temporary Field manual with one installation guide. It then renames the chapter and checks that the rebuilt index says Quick start while the URL stays the same. The first file lists the Handbook mount. The mount index contains the link to the guide. See [Furatena’s deployment reference](https://furatena.dev/docs/operations/deploy/#machine-readable-endpoints) for the other files to check.
