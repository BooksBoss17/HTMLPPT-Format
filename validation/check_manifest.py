"""Verify all files listed in CURRENT-MANIFEST-SHA256.md without importing the validator."""
import hashlib
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "CURRENT-MANIFEST-SHA256.md"


def verify():
    entries = {}
    for line in (ROOT / MANIFEST).read_text(encoding="utf-8").splitlines():
        if not line.startswith("| `"):
            continue
        m = re.fullmatch(r"\| `([^`]+)` \| `([0-9a-f]{64})` \|", line)
        if not m:
            raise ValueError("Malformed manifest row")
        name, digest = m.groups()
        local = ROOT / name
        if name in entries or name == MANIFEST or not local.resolve().is_relative_to(ROOT):
            raise ValueError("Unexpected entry: " + name)
        if not local.is_file() or local.is_symlink() or hashlib.sha256(local.read_bytes()).hexdigest() != digest:
            raise ValueError("Missing file or digest mismatch: " + name)
        entries[name] = digest
    if not entries:
        raise ValueError("Empty manifest")
    if (ROOT / ".git").exists():
        tree = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
        expected = set(tree.decode("utf-8").rstrip("\0").split("\0")) - {MANIFEST}
        if expected != entries.keys():
            raise ValueError("Manifest coverage differs from the index: " + str(expected ^ entries.keys()))
    print("Verified", len(entries), "files")


if __name__ == "__main__":
    verify()
