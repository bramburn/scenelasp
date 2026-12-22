#!/usr/bin/env python3
"""Offline before/after Windows machine-snapshot differ (stdlib only, read-only).

Reads the tree produced by `snapshot.ps1`:
  <root>/before|after/{metadata.txt, fs/*.tsv, sys/*, reg/*.reg, vendor_paths_probe.txt}

Usage:
  python tools/snapshot_diff.py --root C:/Users/nitr0/install-snapshots/scene-new \
      --json-out evidence/raw/snapshot-diff-2027.json
  python tools/snapshot_diff.py --before DIR --after DIR [--skip-reg]

Writes a text summary to stdout and optional JSON (`--json-out`). It never
modifies the snapshots.
"""
import argparse
import collections
import io
import json
import os
import re
import sys
import time

DEFAULT_FOCUS = r"FARO|SCENE|HASP|SafeNet|Sentinel|Aladdin|Thales|3Dconnexion"
DEFAULT_NOISE = r"\\WindowsApps\\"
DEFAULT_REG_FILTER = r"FARO|SCENE|HASP|SafeNet|Sentinel|Aladdin|Thales|3Dconnexion"


def read_kv(path):
    out = {}
    if not os.path.exists(path):
        return out
    with io.open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            line = line.strip("\ufeff").rstrip("\r\n")
            if "=" in line:
                k, v = line.split("=", 1)
                out[k.strip()] = v.strip()
    return out


def parse_fs(path):
    """Return {full_path: {type, size, mtime}} from one fs/<root>.tsv file."""
    out = {}
    with io.open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) < 2:
                continue
            typ, full = parts[0], parts[1]
            size = None
            if len(parts) > 2:
                try:
                    size = int(parts[2])
                except ValueError:
                    size = None
            mtime = parts[3] if len(parts) > 3 else None
            out[full] = {"type": typ, "size": size, "mtime": mtime}
    return out


def make_bucket(path):
    parts = path.split("\\")
    low = path.lower()
    if low.startswith("c:\\users\\") and len(parts) >= 6 and parts[3].lower() == "appdata":
        # C:\Users\<user>\AppData\<Local|Roaming>\<Vendor>
        return "\\".join(parts[:6])
    if low.startswith("c:\\program files (x86)\\"):
        return "\\".join(parts[:4])
    if low.startswith("c:\\program files\\"):
        return "\\".join(parts[:3])
    if low.startswith("c:\\programdata\\"):
        return "\\".join(parts[:3])
    if low.startswith("c:\\windows\\system32\\drivers\\") or low.startswith("c:\\windows\\system32\\driverstore\\"):
        return "\\".join(parts[:4])
    if low.startswith("c:\\windows\\"):
        return "\\".join(parts[:3])
    if len(parts) > 3:
        return "\\".join(parts[:3])
    return "\\".join(parts[:-1]) or path


def bucket_summary(items, noise_re, max_paths, include_noise):
    """Group [(path, entry)] by bucket; separate noise paths."""
    buckets = collections.defaultdict(list)
    noise = []
    for path, entry in items:
        if noise_re and noise_re.search(path):
            noise.append(path)
            continue
        buckets[make_bucket(path)].append((path, entry))
    out = {}
    for name in sorted(buckets, key=lambda b: (-len(buckets[b]), b)):
        rows = sorted(buckets[name])
        keep = rows if len(rows) <= max_paths else rows[:max_paths]
        out[name] = {
            "count": len(rows),
            "paths": [{"path": p, **e} for p, e in keep],
            "truncated": len(rows) > len(keep),
        }
    if include_noise and noise:
        out["<noise>"] = {
            "count": len(noise),
            "paths": [{"path": p, **{}} for p in sorted(noise)[:max_paths]],
            "truncated": len(noise) > max_paths,
        }
    return out, len(noise)


def diff_fs(bdir, adir, noise_re, max_paths, include_noise, focus_re):
    bdf, adf = os.path.join(bdir, "fs"), os.path.join(adir, "fs")
    names = sorted(set(
        [n for n in (os.listdir(bdf) if os.path.isdir(bdf) else []) if n.endswith(".tsv")] +
        [n for n in (os.listdir(adf) if os.path.isdir(adf) else []) if n.endswith(".tsv")]
    ))
    result = {}
    for name in names:
        root = name[:-4]
        bp, ap = os.path.join(bdf, name), os.path.join(adf, name)
        before = parse_fs(bp) if os.path.exists(bp) else {}
        after = parse_fs(ap) if os.path.exists(ap) else {}
        bset, aset = set(before), set(after)
        added = [(p, after[p]) for p in sorted(aset - bset)]
        removed = [(p, before[p]) for p in sorted(bset - aset)]
        changed = []
        for p in sorted(bset & aset):
            b, a = before[p], after[p]
            if b["type"] != a["type"] or b["size"] != a["size"] or (
                b["type"] == "F" and b.get("mtime") != a.get("mtime")
            ):
                changed.append({"path": p, "before": b, "after": a})
        ab, anoise = bucket_summary(added, noise_re, max_paths, include_noise)
        rb, rnoise = bucket_summary(removed, noise_re, max_paths, include_noise)
        focus = [p for p, _ in added if focus_re.search(p)]
        result[root] = {
            "before_count": len(before),
            "after_count": len(after),
            "added": len(added),
            "removed": len(removed),
            "added_files": sum(1 for _, e in added if e["type"] == "F"),
            "added_dirs": sum(1 for _, e in added if e["type"] == "D"),
            "removed_files": sum(1 for _, e in removed if e["type"] == "F"),
            "removed_dirs": sum(1 for _, e in removed if e["type"] == "D"),
            "changed_count": len(changed),
            "noise_added": anoise,
            "noise_removed": rnoise,
            "added_buckets": ab,
            "removed_buckets": rb,
            "focus_added": focus[:max_paths],
            "focus_added_truncated": len(focus) > max_paths,
            "changed": changed[:max_paths],
            "changed_truncated": len(changed) > max_paths,
        }
    return result


def parse_vendor_probe(path):
    out = {}
    if not os.path.exists(path):
        return out
    with io.open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if "\t" in line:
                status, target = line.split("\t", 1)
            else:
                parts = line.split(None, 1)
                if len(parts) != 2:
                    continue
                status, target = parts
            out[target.strip()] = status.strip()
    return out


def diff_vendor_probe(bdir, adir):
    before = parse_vendor_probe(os.path.join(bdir, "vendor_paths_probe.txt"))
    after = parse_vendor_probe(os.path.join(adir, "vendor_paths_probe.txt"))
    newly_present, newly_absent, changed = [], [], []
    for path in sorted(set(before) | set(after)):
        b, a = before.get(path), after.get(path)
        if b == a:
            continue
        if b == "ABSENT" and a != "ABSENT":
            newly_present.append({"path": path, "before": b, "after": a})
        elif a == "ABSENT" and b != "ABSENT":
            newly_absent.append({"path": path, "before": b, "after": a})
        else:
            changed.append({"path": path, "before": b, "after": a})
    present_b = sorted(p for p, s in before.items() if s != "ABSENT")
    present_a = sorted(p for p, s in after.items() if s != "ABSENT")
    return {
        "total": len(set(before) | set(after)),
        "present_before": present_b,
        "present_after": present_a,
        "newly_present": newly_present,
        "newly_absent": newly_absent,
        "changed": changed,
    }


def parse_sys_lines(path):
    lines = []
    with io.open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            s = line.rstrip("\r\n")
            if s.strip():
                lines.append(s)
    return lines


def diff_sys(bdir, adir, max_lines, focus_re):
    bsd, asd = os.path.join(bdir, "sys"), os.path.join(adir, "sys")
    names = sorted(set(
        (os.listdir(bsd) if os.path.isdir(bsd) else []) +
        (os.listdir(asd) if os.path.isdir(asd) else [])
    ))
    result = {}
    for name in names:
        bp, ap = os.path.join(bsd, name), os.path.join(asd, name)
        if not (os.path.isfile(bp) or os.path.isfile(ap)):
            continue
        before = parse_sys_lines(bp) if os.path.isfile(bp) else []
        after = parse_sys_lines(ap) if os.path.isfile(ap) else []
        bset, aset = set(before), set(after)
        added = sorted(aset - bset)
        removed = sorted(bset - aset)
        # put focus-matching lines first so they survive truncation
        added_focus = [x for x in added if focus_re.search(x)]
        removed_focus = [x for x in removed if focus_re.search(x)]
        added_keep = added_focus + [x for x in added if x not in set(added_focus)]
        removed_keep = removed_focus + [x for x in removed if x not in set(removed_focus)]
        result[name] = {
            "before_lines": len(before),
            "after_lines": len(after),
            "added_count": len(added),
            "removed_count": len(removed),
            "added_focus_count": len(added_focus),
            "removed_focus_count": len(removed_focus),
            "added": added_keep[:max_lines],
            "removed": removed_keep[:max_lines],
            "truncated": len(added) > max_lines or len(removed) > max_lines,
        }
    return result


def scan_reg_keys(path):
    """Stream a UTF-16LE .reg export and return the set of key paths."""
    keys = set()
    with io.open(path, "r", encoding="utf-16-le", errors="replace", newline=None) as f:
        for raw in f:
            line = raw.rstrip("\r\n")
            if line and line[0] == "\ufeff":
                line = line[1:]
            if line and line[0] == "[" and line.endswith("]"):
                keys.add(line[1:-1])
    return keys


def scan_reg_values(path, targets, max_val_len):
    """Return {key: {value_name: preview}} only for keys present in `targets`."""
    matched = {}
    cur_key = None
    cur_val = None
    active = False
    with io.open(path, "r", encoding="utf-16-le", errors="replace", newline=None) as f:
        for raw in f:
            line = raw.rstrip("\r\n")
            if not line:
                continue
            if line[0] == "\ufeff":
                line = line[1:]
            if not line:
                continue
            c0 = line[0]
            if c0 == "[" and line.endswith("]"):
                cur_key = line[1:-1]
                active = cur_key in targets
                if active:
                    matched.setdefault(cur_key, {})
                cur_val = None
                continue
            if cur_key is None:
                continue
            if c0 == '"' or line.startswith("@="):
                if c0 == '"':
                    i, esc = 1, False
                    end = None
                    while i < len(line):
                        c = line[i]
                        if esc:
                            esc = False
                        elif c == "\\":
                            esc = True
                        elif c == '"':
                            end = i
                            break
                        i += 1
                    if end is None:
                        continue
                    name = line[1:end]
                    rest = line[end + 1:]
                    data = rest[1:] if rest.startswith("=") else rest
                else:
                    name = "@"
                    data = line[2:]
                if active:
                    if len(data) > max_val_len:
                        data = data[:max_val_len] + "…"
                    matched[cur_key][name] = data
                cur_val = name
            elif c0 != ";":
                # continuation (multiline hex data) of the previous value
                if active and cur_val is not None:
                    prev = matched[cur_key].get(cur_val, "")
                    if len(prev) <= max_val_len:
                        add = line.strip()
                        if len(prev) + len(add) > max_val_len:
                            add = add[: max_val_len - len(prev)] + "…"
                        matched[cur_key][cur_val] = prev + add
    return matched


def diff_reg(bdir, adir, key_filter, focus_re, max_val_len, max_keys):
    brd, ard = os.path.join(bdir, "reg"), os.path.join(adir, "reg")
    names = sorted(set(
        [n for n in (os.listdir(brd) if os.path.isdir(brd) else []) if n.endswith(".reg")] +
        [n for n in (os.listdir(ard) if os.path.isdir(ard) else []) if n.endswith(".reg")]
    ))
    result = {}
    for name in names:
        bp, ap = os.path.join(brd, name), os.path.join(ard, name)
        kb = scan_reg_keys(bp) if os.path.exists(bp) else set()
        ka = scan_reg_keys(ap) if os.path.exists(ap) else set()
        added = ka - kb
        removed = kb - ka
        matched_before_keys = {k for k in kb if key_filter.search(k)}
        matched_after_keys = {k for k in ka if key_filter.search(k)}
        targets_after = added | matched_after_keys
        targets_before = removed | matched_before_keys
        va = scan_reg_values(ap, targets_after, max_val_len) if os.path.exists(ap) else {}
        vb = scan_reg_values(bp, targets_before, max_val_len) if os.path.exists(bp) else {}

        def notable(keys, vals):
            out = {}
            for k in sorted(keys):
                v = vals.get(k, {})
                if key_filter.search(k) or any(focus_re.search(str(x)) for x in v.values()):
                    out[k] = v
                    if len(out) >= max_keys:
                        break
            return out

        notable_added = notable(added, va)
        notable_removed = notable(removed, vb)
        val_added, val_removed, val_changed = {}, {}, {}
        for k in sorted(matched_before_keys & matched_after_keys):
            bv, av = vb.get(k, {}), va.get(k, {})
            a_only = {n: av[n] for n in av if n not in bv}
            r_only = {n: bv[n] for n in bv if n not in av}
            ch = {n: {"before": bv[n], "after": av[n]} for n in av if n in bv and bv[n] != av[n]}
            if a_only:
                val_added[k] = a_only
            if r_only:
                val_removed[k] = r_only
            if ch:
                val_changed[k] = ch
        result[name] = {
            "keys_before": len(kb),
            "keys_after": len(ka),
            "keys_added_count": len(added),
            "keys_removed_count": len(removed),
            "notable_keys_added": notable_added,
            "notable_keys_removed": notable_removed,
            "notable_keys_added_truncated": len(notable_added) >= max_keys,
            "notable_keys_removed_truncated": len(notable_removed) >= max_keys,
            "matched_values_added": val_added,
            "matched_values_removed": val_removed,
            "matched_values_changed": val_changed,
            "added_key_sample": sorted(added)[:20],
            "removed_key_sample": sorted(removed)[:20],
        }
    return result


def export_log(path):
    out = []
    if not os.path.exists(path):
        return out
    with io.open(path, "r", encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            s = line.rstrip("\r\n")
            if not s.strip():
                continue
            if "->" in s or "access is denied" in s.lower():
                out.append(s.strip())
    return out


def summarize_text(d):
    L = []
    m = d.get("metadata", {})
    b, a = m.get("before", {}), m.get("after", {})
    L.append("== Snapshot metadata ==")
    for side, md in (("before", b), ("after", a)):
        L.append(f"{side}: label={md.get('label')} started={md.get('started_utc')} "
                 f"free_C={md.get('free_bytes_C')} installer_path={md.get('installer_path') or ''} "
                 f"installer_sha256={md.get('installer_sha256') or ''} installer_size={md.get('installer_size') or ''}")
    if m.get("free_bytes_delta") is not None:
        L.append(f"free C: delta = {m['free_bytes_delta']} bytes ({m['free_bytes_delta']/1024**3:.2f} GiB)")
    L.append("")
    L.append("== Filesystem diff ==")
    for root, r in sorted(d.get("fs", {}).items()):
        L.append(f"-- {root}: added {r['added']} ({r.get('added_files', '?')} files, {r.get('added_dirs', '?')} dirs) "
                 f"removed {r['removed']} ({r.get('removed_files', '?')} files, {r.get('removed_dirs', '?')} dirs) "
                 f"changed {r['changed_count']} "
                 f"(counts before {r['before_count']} after {r['after_count']}; noise +{r['noise_added']} -{r['noise_removed']})")
        for label, key in (("added", "added_buckets"), ("removed", "removed_buckets")):
            for bk, info in list(r[key].items())[:12]:
                L.append(f"   {label:7s} {info['count']:5d}  {bk}")
        if r.get("focus_added"):
            L.append("   notable added:")
            for p in r["focus_added"][:25]:
                L.append(f"     + {p}")
            if len(r["focus_added"]) > 25:
                L.append(f"     ... {len(r['focus_added'])-25} more")
    L.append("")
    vp = d.get("vendor_paths_probe", {})
    L.append(f"== vendor_paths_probe: {vp.get('total',0)} paths, "
             f"present before {len(vp.get('present_before',[]))}, after {len(vp.get('present_after',[]))} ==")
    for row in vp.get("newly_present", []):
        L.append(f"   NEWLY PRESENT: {row['path']} ({row['before']} -> {row['after']})")
    for row in vp.get("newly_absent", []):
        L.append(f"   NEWLY ABSENT:  {row['path']} ({row['before']} -> {row['after']})")
    for row in vp.get("changed", []):
        L.append(f"   CHANGED:       {row['path']} ({row['before']} -> {row['after']})")
    L.append("")
    L.append("== sys/ dumps with changes ==")
    for name, r in d.get("sys", {}).items():
        if r["added_count"] == 0 and r["removed_count"] == 0:
            continue
        L.append(f"-- {name}: +{r['added_count']} -{r['removed_count']}"
                 + (" (truncated in JSON)" if r.get("truncated") else ""))
        for x in r["added"][:15]:
            L.append(f"   + {x}")
        if len(r["added"]) > 15:
            L.append(f"   ... {len(r['added'])-15} more added")
        for x in r["removed"][:6]:
            L.append(f"   - {x}")
        if len(r["removed"]) > 6:
            L.append(f"   ... {len(r['removed'])-6} more removed")
    L.append("")
    L.append("== Registry diff (matched keys/values) ==")
    reg = d.get("registry")
    if not reg or reg.get("skipped"):
        L.append("(registry diff skipped)")
    else:
        for hive, r in reg.items():
            if r["keys_added_count"] == 0 and r["keys_removed_count"] == 0 and \
               not r["matched_values_added"] and not r["matched_values_removed"] and not r["matched_values_changed"]:
                continue
            L.append(f"-- {hive}: keys +{r['keys_added_count']} -{r['keys_removed_count']} "
                     f"(total {r['keys_before']} -> {r['keys_after']})")
            for k, vals in list(r["notable_keys_added"].items())[:20]:
                L.append(f"   + KEY {k}")
                for n, v in list(vals.items())[:6]:
                    L.append(f"       {n} = {v[:120]}")
            for k, vals in list(r["notable_keys_removed"].items())[:10]:
                L.append(f"   - KEY {k}")
            for k, vals in list(r["matched_values_changed"].items())[:20]:
                for n, ch in list(vals.items())[:6]:
                    L.append(f"   ~ {k} :: {n}: {str(ch['before'])[:80]} -> {str(ch['after'])[:80]}")
    L.append("")
    logs = d.get("registry_export_log", {})
    if logs.get("before") or logs.get("after"):
        L.append("== Registry export log warnings ==")
        for side in ("before", "after"):
            for line in logs.get(side, []):
                L.append(f"   {side}: {line}")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="snapshot version root containing before/ and after/")
    ap.add_argument("--before", help="explicit before directory")
    ap.add_argument("--after", help="explicit after directory")
    ap.add_argument("--json-out", help="write structured JSON result to this path")
    ap.add_argument("--text-out", help="also write the text summary to this path")
    ap.add_argument("--skip-fs", action="store_true")
    ap.add_argument("--skip-sys", action="store_true")
    ap.add_argument("--skip-reg", action="store_true", help="skip UTF-16LE .reg parsing (slow on huge hives)")
    ap.add_argument("--include-noise", action="store_true", help="include noise paths (e.g. WindowsApps) in JSON")
    ap.add_argument("--noise-regex", default=DEFAULT_NOISE)
    ap.add_argument("--focus-regex", default=DEFAULT_FOCUS)
    ap.add_argument("--reg-filter", default=DEFAULT_REG_FILTER)
    ap.add_argument("--max-paths", type=int, default=2000)
    ap.add_argument("--max-sys-lines", type=int, default=200)
    ap.add_argument("--max-val-len", type=int, default=400)
    ap.add_argument("--max-keys", type=int, default=400)
    args = ap.parse_args(argv)

    if args.root:
        bdir = os.path.join(args.root, "before")
        adir = os.path.join(args.root, "after")
    else:
        bdir, adir = args.before, args.after
    if not bdir or not adir:
        ap.error("give --root DIR or both --before DIR and --after DIR")
    bdir, adir = os.path.abspath(bdir), os.path.abspath(adir)
    missing = [p for p in (bdir, adir) if not os.path.isdir(p)]
    if missing:
        print("snapshot_diff: missing directory/directories: " + ", ".join(missing), file=sys.stderr)
        return 2

    noise_re = re.compile(args.noise_regex, re.I) if args.noise_regex else None
    focus_re = re.compile(args.focus_regex, re.I)
    key_filter = re.compile(args.reg_filter, re.I)

    mb = read_kv(os.path.join(bdir, "metadata.txt"))
    ma = read_kv(os.path.join(adir, "metadata.txt"))
    delta = None
    try:
        delta = int(ma["free_bytes_C"]) - int(mb["free_bytes_C"])
    except Exception:
        pass

    doc = {
        "tool": "snapshot_diff.py",
        "generated_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "before_dir": bdir.replace("\\", "/"),
        "after_dir": adir.replace("\\", "/"),
        "metadata": {"before": mb, "after": ma, "free_bytes_delta": delta},
        "fs": {} if args.skip_fs else diff_fs(bdir, adir, noise_re, args.max_paths, args.include_noise, focus_re),
        "vendor_paths_probe": diff_vendor_probe(bdir, adir),
        "sys": {} if args.skip_sys else diff_sys(bdir, adir, args.max_sys_lines, focus_re),
        "registry_export_log": {
            "before": export_log(os.path.join(bdir, "reg", "export_log.txt")),
            "after": export_log(os.path.join(adir, "reg", "export_log.txt")),
        },
    }
    if args.skip_reg:
        doc["registry"] = {"skipped": True}
    else:
        doc["registry"] = diff_reg(bdir, adir, key_filter, focus_re, args.max_val_len, args.max_keys)

    text = summarize_text(doc)
    sys.stdout.write(text)
    if args.json_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)), exist_ok=True)
        with io.open(args.json_out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(doc, f, indent=1, ensure_ascii=False)
            f.write("\n")
    if args.text_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.text_out)), exist_ok=True)
        with io.open(args.text_out, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
