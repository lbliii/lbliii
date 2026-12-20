# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["furatena==0.8.3"]
# ///
from pathlib import Path
import subprocess
import tempfile

with tempfile.TemporaryDirectory() as directory:
    site = Path(directory)
    (site / "content").mkdir()
    (site / "docs.yaml").write_text(Path("docs.yaml").read_text())
    (site / "content/install.md").write_text(Path("install.md").read_text())
    subprocess.run(["fura", "--app-root", str(site), "build", "--full", "--workers", "1",
                    "--base-url", "https://example.org", str(site / "public")], check=True)
    index = (site / "public/llms.txt").read_text(encoding="utf-8")
    assert "[Handbook](/llms/manual.txt)" in index
    mount = (site / "public/llms/manual.txt").read_text(encoding="utf-8")
    assert "Install" in mount
    print(index, mount[:800])
