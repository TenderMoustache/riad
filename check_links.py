#!/usr/bin/env python3
"""Check every internal link and #anchor in the generated site. Run after build.py."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
pages = [p for p in ROOT.rglob("*.html") if not any(part in {"src", "inbox", ".git", ".git-old-private"} for part in p.parts)]
bad = []
for f in pages:
    for href in re.findall(r'(?:href|src)="([^"]+)"', f.read_text(encoding="utf-8")):
        if href.startswith(("http", "mailto", "data:")):
            continue
        path, _, frag = href.partition("#")
        target = (f.parent / path).resolve() if path else f
        if not target.exists():
            bad.append(f"{f.relative_to(ROOT)} -> {href}")
        elif frag and target.suffix == ".html" and f'id="{frag}"' not in target.read_text(encoding="utf-8"):
            bad.append(f"{f.relative_to(ROOT)} -> {href} (no such anchor)")
print(f"{len(pages)} pages checked; " + ("broken links:\n  " + "\n  ".join(bad) if bad else "no broken links"))
sys.exit(1 if bad else 0)
