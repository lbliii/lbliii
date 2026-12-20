# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = []
# ///

"""Simulate a read-only bundle root without changing the working directory."""
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output
import sys

with TemporaryDirectory() as tmp:
    root = Path(tmp) / "Report.app" / "Contents" / "Frameworks"
    root.mkdir(parents=True)
    (root / "sample.csv").write_text("city\nOslo\n", encoding="utf-8")
    module = root / "app.py"
    module.write_text("""from pathlib import Path
print("Working directory:", Path("sample.csv").exists())
sample = Path(__file__).resolve().with_name("sample.csv")
print("Bundled city:", sample.read_text(encoding="utf-8").splitlines()[1])
""", encoding="utf-8")
    output = check_output([sys.executable, str(module)], cwd=tmp, text=True)
    print(output)
    assert "Working directory: False" in output and "Bundled city: Oslo" in output
