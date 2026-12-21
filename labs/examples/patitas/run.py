# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["patitas==0.7.0"]
# ///
from patitas import Heading, extract_text, parse

for body in ("# Install", "```sh\n# Install\n```"):
    source = "# Handbook\n\n" + body + "\n\n## Run"
    scanned = [line.lstrip("# ") for line in source.splitlines() if line.startswith("#")]
    page = parse(source)
    headings = [extract_text(n) for n in page.children if isinstance(n, Heading)]
    print("Line scan:", scanned, "| Patitas:", headings)
    assert scanned == ["Handbook", "Install", "Run"]
    assert headings == (scanned if body.startswith("#") else ["Handbook", "Run"])
