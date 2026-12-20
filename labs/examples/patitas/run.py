# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["patitas==0.7.0"]
# ///
from patitas import Heading, extract_text, parse

page = parse("# Handbook\n\n```sh\n# Install\n```\n\n## Run")
for node in page.children:
    print(type(node).__name__, extract_text(node))
assert [extract_text(node) for node in page.children if isinstance(node, Heading)] == ["Handbook", "Run"]
