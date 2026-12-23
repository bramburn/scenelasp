#!/usr/bin/env python3
"""Audit helper: verify SHA-256 digests cited in docs-rea docs against real files.

Usage:
  python tools/verify_doc_hashes.py                 # all docs-rea/*.md
  python tools/verify_doc_hashes.py docs-rea/install-diff-2019.md [...]
Read-only; never modifies the install trees or the docs."""
import hashlib
import io
import json
import os
import re
import sys

ROOT = "C:/dev/scenelasp"
DOCS = os.path.join(ROOT, "docs-rea")
MAX_HASH_BYTES = 500 * 1024 * 1024

ROOTS = [
    r"C:/Program Files/FARO/SCENE",
    r"C:/Program Files (x86)/Common Files/Aladdin Shared/HASP",
    r"C:/ProgramData/SafeNet Sentinel",
    r"C:/ProgramData/FARO",
 r"C:/ProgramData/FARO Technologies",
    r"C:/Users/nitr0/AppData/Local/FARO",
    r"C:/Users/nitr0/AppData/Roaming/FARO",
    r"C:/Users/nitr0/Downloads/HASP AND SCENE 2019.0.0.1457_kaps",
    os.path.join(ROOT, "evidence"),
    os.path.join(ROOT, "extracted"),
    os.path.join(ROOT, "artifacts"),
]


def build_digest_map():
    digest_of = {}
    for root in ROOTS:
        if not os.path.isdir(root):
            continue
        for dp, dn, fn in os.walk(root):
            for f in fn:
                p = os.path.join(dp, f)
                try:
                    if os.path.getsize(p) > MAX_HASH_BYTES:
                        continue
                    h = hashlib.sha256(open(p, "rb").read()).hexdigest()
                    digest_of.setdefault(h, []).append(p.replace("\\", "/"))
                except Exception:
                    continue
    return digest_of


def main(argv):
    paths = argv[1:]
    if not paths:
        paths = [os.path.join(DOCS, n) for n in sorted(os.listdir(DOCS))
                 if n.endswith(".md") and n != "README.md"]
    digest_of = build_digest_map()
    out = []
    for doc in paths:
        text = io.open(doc, encoding="utf-8").read()
        cited = sorted(set(m.lower() for m in re.findall(r"\b[0-9a-fA-F]{64}\b", text)))
        resolved = {c: digest_of[c] for c in cited if c in digest_of}
        missing = [c for c in cited if c not in digest_of]
        out.append({
            "doc": doc.replace("\\", "/"),
            "cited_sha256": len(cited),
            "resolved_to_file": len(cited) - len(missing),
            "resolved": resolved,
            "unresolved": missing,
        })
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
