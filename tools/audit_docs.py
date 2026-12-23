#!/usr/bin/env python3
"""Workspace audit: docs-rea index integrity, per-doc headers, evidence-map paths
and SHA-256 citation resolution. Read-only; writes evidence/audit-docs-consistency.json."""
import hashlib
import io
import json
import os
import re

ROOT = "C:/dev/scenelasp"
DOCS = os.path.join(ROOT, "docs-rea")
OUT = os.path.join(ROOT, "evidence", "audit-docs-consistency.json")
MAX_HASH_BYTES = 2 * 1024 * 1024 * 1024

# Roots searched for cited SHA-256 digests (installed products + workspace + downloads).
HASH_ROOTS = [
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


def main():
    index_path = os.path.join(DOCS, "README.md")
    index = io.open(index_path, encoding="utf-8").read()
    rows = re.findall(r"^\| \[([^\]]+)\]\(([^)]+)\) \| (.*?) \| (\w+) \|", index, re.M)
    report = {"index_rows": [], "docs": {}, "evidence_map_missing": [], "sha256_unresolved": []}

    for title, link, subject, status in rows:
        p = os.path.join(DOCS, link)
        report["index_rows"].append({"doc": link, "status": status, "exists": os.path.exists(p)})

    for name in sorted(os.listdir(DOCS)):
        if not name.endswith(".md") or name == "README.md":
            continue
        text = io.open(os.path.join(DOCS, name), encoding="utf-8").read()
        first = text.splitlines()[0] if text.splitlines() else ""
        cited = sorted(set(m.lower() for m in re.findall(r"\b[0-9a-fA-F]{64}\b", text)))
        report["docs"][name] = {
            "bytes": len(text.encode("utf-8")),
            "title": first,
            "registered_in_index": any(r["doc"] == name for r in report["index_rows"]),
            "has_date": bool(re.search(r"20\d\d-\d\d-\d\d", text)),
            "has_method": bool(re.search(r"method", text, re.I)),
            "has_confidence_legend": bool(re.search(r"observed|derived|inferred", text, re.I)),
            "has_unknowns_section": bool(re.search(r"Unknowns", text)),
            "sha256_citations": len(cited),
        }

    # evidence-map rows: backticked ../ paths in docs-rea/README.md
    for rel in sorted(set(re.findall(r"`\.\./([^`]+)`", index))):
        if "*" in rel or "<" in rel or "…" in rel:
            continue
        if not os.path.exists(os.path.join(ROOT, rel)):
            report["evidence_map_missing"].append(rel)

    # resolve cited digests against install tree + workspace artifacts
    digests = {}
    hashed_files = 0
    for base in HASH_ROOTS:
        if not os.path.isdir(base):
            continue
        for dp, dn, fn in os.walk(base):
            for f in fn:
                p = os.path.join(dp, f)
                try:
                    if os.path.getsize(p) > MAX_HASH_BYTES:
                        continue
                    h = hashlib.sha256(open(p, "rb").read()).hexdigest()
                    digests[h] = p.replace("\\", "/")
                    hashed_files += 1
                except Exception:
                    pass
    allcited = set()
    for name in report["docs"]:
        text = io.open(os.path.join(DOCS, name), encoding="utf-8").read()
        allcited |= set(m.lower() for m in re.findall(r"\b[0-9a-fA-F]{64}\b", text))
    report["sha256_citations_total"] = len(allcited)
    report["sha256_resolved_to_file"] = len([c for c in allcited if c in digests])
    report["sha256_unresolved"] = sorted(c for c in allcited if c not in digests)
    report["hashed_files"] = hashed_files

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=1)
        f.write("\n")

    summary = {
        "index_rows": len(report["index_rows"]),
        "docs": len(report["docs"]),
        "docs_unregistered": [n for n, d in report["docs"].items() if not d["registered_in_index"]],
        "docs_missing_date_or_method_or_confidence_or_unknowns": [
            n for n, d in report["docs"].items()
            if not (d["has_date"] and d["has_method"] and d["has_confidence_legend"] and d["has_unknowns_section"])
        ],
        "index_rows_missing_files": [r["doc"] for r in report["index_rows"] if not r["exists"]],
        "evidence_map_missing": report["evidence_map_missing"],
        "sha256_citations_total": report["sha256_citations_total"],
        "sha256_resolved_to_file": report["sha256_resolved_to_file"],
        "sha256_unresolved": report["sha256_unresolved"],
        "hashed_files": hashed_files,
        "output": OUT.replace("\\", "/"),
    }
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
