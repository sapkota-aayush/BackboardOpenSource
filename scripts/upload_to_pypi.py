"""Read .pypirc from project and run twine upload. No PowerShell execution policy needed."""
import os
import re
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
pypirc = root / ".pypirc"
if not pypirc.exists():
    print("Error: .pypirc not found in", root, file=sys.stderr)
    sys.exit(1)

text = pypirc.read_text()
m = re.search(r"password\s*=\s*(.+)", text)
if not m:
    print("Error: .pypirc must contain a line: password = YOUR_PYPI_TOKEN", file=sys.stderr)
    sys.exit(1)

token = m.group(1).strip()
env = os.environ.copy()
env["TWINE_USERNAME"] = "__token__"
env["TWINE_PASSWORD"] = token

os.chdir(root)
dist = root / "dist"
if not dist.exists():
    print("Error: dist/ not found. Run: python -m build", file=sys.stderr)
    sys.exit(1)
# Only upload current version (ignore old builds in dist/)
pyproject = root / "pyproject.toml"
version = "0.2.0"
if pyproject.exists():
    m = re.search(r'version\s*=\s*["\']([^"\']+)["\']', pyproject.read_text())
    if m:
        version = m.group(1)
files = [
    str(f)
    for f in dist.iterdir()
    if f.suffix in (".whl", ".gz")
    and (f"-{version}-" in f.name or f"-{version}.tar" in f.name)
]
if not files:
    print(f"Error: no dist files for version {version} in dist/. Run: python -m build", file=sys.stderr)
    sys.exit(1)
subprocess.run([sys.executable, "-m", "twine", "upload"] + files, env=env, check=True)
