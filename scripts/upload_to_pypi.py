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
files = [str(f) for f in dist.iterdir() if f.suffix in (".whl", ".gz")]
if not files:
    print("Error: no .whl or .tar.gz in dist/", file=sys.stderr)
    sys.exit(1)
subprocess.run([sys.executable, "-m", "twine", "upload"] + files, env=env, check=True)
