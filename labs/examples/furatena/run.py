# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["furatena==0.10.1"]
# ///
"""Rename one chapter and see which index changes on a fresh export."""
from pathlib import Path
import subprocess
import tempfile

original = Path("install.md").read_text()
handwritten = "[Install](/install.md)"
with tempfile.TemporaryDirectory() as directory:
    site = Path(directory)
    (site / "content").mkdir()
    (site / "docs.yaml").write_text(Path("docs.yaml").read_text())
    for title, folder in [("Install", "first"), ("Quick start", "second")]:
        (site / "content/install.md").write_text(original.replace("Install", title))
        target = site / folder
        subprocess.run(["fura", "--app-root", str(site), "build", "--full", "--workers", "1",
                        "--base-url", "https://example.org", str(target)], check=True)
        index = (target / "llms.txt").read_text()
        mount = (target / "llms/manual.txt").read_text()
        assert "[Handbook](/llms/manual.txt)" in index
        link = f"[{title}](/install.md)"
        assert link in mount
        assert (target / "install.md").is_file()
        if title != "Install":
            assert handwritten not in mount
        print("Saved list:", handwritten, " | Generated:", link, flush=True)
