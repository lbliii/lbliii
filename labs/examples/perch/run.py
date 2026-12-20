# /// script
# requires-python = ">=3.14,<3.15"
# dependencies = ["chirp-perch @ git+https://github.com/lbliii/chirp.git@9d9396b8223c60be22fbeeb40857e2f2f25d824a#subdirectory=desktop"]
# ///
from pathlib import Path
from subprocess import check_output

sample = Path("sample.csv").resolve(strict=True)
plan = check_output(["perch", "build", "--dry-run"], text=True)
lines = [line.strip() for line in plan.splitlines()]
assert any(flag == "--add-data" and value == f"{sample}:."
           for flag, value in zip(lines, lines[1:]))

print("Bundled at the data root", sample.name)
