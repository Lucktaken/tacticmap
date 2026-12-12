"""Check repository-facing language, frozen artifacts and issue dependencies."""

import hashlib
import json
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parents[1]
frozen = {
    "SI671_Project_Proposal.docx": "BDFADE710E21EE9E205DBFB9595925923966D94BBC0F4B80C5B5F330B9065945",
    "SI671_Project_Proposal.pdf": "20EA78C89FC5C16326DE21D3F5C56CE0EF1137BB73FFF7FCFE906B8A0214CF09",
}
for name, expected in frozen.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest().upper() == expected, name
paths = subprocess.check_output(["git", "ls-files"], cwd=root, text=True).splitlines()
for name in paths:
    path = root / name
    if not path.exists() or path.suffix.lower() in {".docx", ".pptx", ".pdf", ".png", ".jpg", ".gif", ".mp4", ".parquet", ".zip"}:
        continue
    text = path.read_text(encoding="utf-8")
    assert not re.search(r"[\u3400-\u9fff]", text), "Non-English repository text: " + name
    assert "\ufffd" not in text, "Invalid Unicode: " + name
plan = json.loads((root / "docs/issue_plan.json").read_text(encoding="utf-8"))["issues"]
by_id = {row["key"]: row for row in plan}
visited, active = set(), set()


def visit(key):
    assert key in by_id, "Unknown issue prerequisite: " + key
    if key in visited:
        return
    assert key not in active, "Dependency cycle: " + key
    active.add(key)
    for parent in by_id[key]["depends"]:
        visit(parent)
    active.remove(key)
    visited.add(key)


for key in by_id:
    visit(key)
print("Verified frozen proposal, English repository text, and acyclic issue prerequisites.")
