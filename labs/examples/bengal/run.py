# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["bengal==0.5.1", "pyyaml"]
# ///
from pathlib import Path
import yaml
from bengal.core.page.frontmatter import Frontmatter

header = Path("guide.md").read_text(encoding="utf-8").split("---", 2)[1]
fields = yaml.safe_load(header)
if not isinstance(fields["draft"], bool):
    raise ValueError("Use the YAML boolean false without quotes")
meta = Frontmatter.from_dict(fields)
print(meta.title, meta.tags, meta.draft)
assert meta.draft is False
