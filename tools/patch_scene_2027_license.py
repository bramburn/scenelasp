#!/usr/bin/env python3
"""patch_scene_2027_license.py - reversible offline licence-gate patcher for
FARO SCENE 2027 SCENE.exe (startup licence gate; 2027.0.2.18133 + 2027.0.1.17980).

Pure Python standard library. No third-party dependencies, no network access.

Supported builds (size 6,115,200 B each, PE32+ x64, image base 0x140000000,
7 sections, target in .text, prologue 48 89 5c 24 08 44 at the gate):

 2027.0.2.18133  SHA-256 cd10349aa89d2cb4fe69ed3dd443e4b11fec40e8bb4ef513798dff3c7c172977
                 function sub_1400bf270 (iQ::startupLicenseGate)
                 VA 0x1400bf270, RVA 0xBF270, file offset 0x0BE670 (779888)
 2027.0.1.17980  SHA-256 e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf
                 function sub_1400bf260 (iQ::startupLicenseGate)
                 VA 0x1400bf260, RVA 0xBF260, file offset 0x0BE660 (779872)

Patch bytes (both builds):
 original first 6 bytes: 48 89 5c 24 08 44
 patched 6 bytes: B8 01 00 00 00 C3 (mov eax, 1 ; ret)

The build is identified from the whole-file SHA-256; the gate coordinates come
from a per-build table (never a blind offset). The PE section table is parsed
to resolve the RVA -> file offset; the .text section name, expected original
prologue bytes and the build's known baseline SHA-256 are verified before any
write. Unknown builds are refused. Re-apply is idempotent: the patched site
must be exactly the 6 patched bytes and reverting those 6 bytes must reproduce
the exact baseline SHA-256 of that build.

The patch invalidates SCENE.exe's Authenticode signature and stored PE
checksum; the patcher does not (and cannot) re-sign or update them. A dated
backup <file>.bak-<YYYYMMDD> is created with shutil.copy2 and verified by
SHA-256 before the target is modified in place.

Commands:
 check --file PATH [--json] [--report OUT]
 apply --file PATH [--json] [--report OUT] [--suffix bak-YYYYMMDD]
 verify --file PATH [--json] [--report OUT]
 restore --file PATH [--backup PATH] [--json] [--report OUT]

PATH defaults to the installed 2027.0.2.18133 SCENE.exe. A positional path is
also accepted.
"""

from __future__ import annotations

import argparse
import ctypes
import datetime as _dt
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path

BUILDS = [
    {
        "label": "2027.0.2.18133",
        "baseline_sha256":
            "cd10349aa89d2cb4fe69ed3dd443e4b11fec40e8bb4ef513798dff3c7c172977",
        "target_va": 0x1400BF270,
        "expected_file_offset": 0xBE670,
        "function": "sub_1400bf270",
         "default_file": r"C:\Program Files\FARO\SCENE\2027.0.2.18133\SCENE.exe",
    },
    {
        "label": "2027.0.1.17980",
        "baseline_sha256":
            "e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf",
        "target_va": 0x1400BF260,
        "expected_file_offset": 0xBE660,
        "function": "sub_1400bf260",
         "default_file": r"C:\Program Files\FARO\SCENE\2027.0.1.17980\SCENE.exe",
    },
]
DEFAULT_BUILD = BUILDS[0]

BASELINE_SIZE = 6_115_200
IMAGE_BASE = 0x140000000
EXPECTED_SECTIONS = 7
EXPECTED_SECTION_NAME = ".text"

ORIGINAL_BYTES = bytes.fromhex("48895c240844")
PATCHED_BYTES = bytes.fromhex("b801000000c3")

PROCESS_NAME = "SCENE.exe"

# Filled by activate_build(); module globals keep the report helpers and
# inspect_image() build-agnostic.
ACTIVE_BUILD = DEFAULT_BUILD
BASELINE_SHA256 = DEFAULT_BUILD["baseline_sha256"]
TARGET_VA = DEFAULT_BUILD["target_va"]
TARGET_RVA = TARGET_VA - IMAGE_BASE
EXPECTED_FILE_OFFSET = DEFAULT_BUILD["expected_file_offset"]
DEFAULT_FILE = Path(DEFAULT_BUILD["default_file"])
NOTES = []


def activate_build(build: dict) -> None:
    """Select the build profile the module constants describe."""
    global ACTIVE_BUILD, BASELINE_SHA256, TARGET_VA, TARGET_RVA
    global EXPECTED_FILE_OFFSET, DEFAULT_FILE, NOTES
    ACTIVE_BUILD = build
    BASELINE_SHA256 = build["baseline_sha256"]
    TARGET_VA = build["target_va"]
    TARGET_RVA = TARGET_VA - IMAGE_BASE
    EXPECTED_FILE_OFFSET = build["expected_file_offset"]
    DEFAULT_FILE = Path(build["default_file"])
    NOTES = [
        "Patch modifies only the first 6 bytes of %s "
        "(startup licence gate) to 'mov eax,1; ret'." % build["function"],
        "Build profile: %s (baseline SHA-256 %s)."
        % (build["label"], build["baseline_sha256"]),
        "Authenticode signature and stored PE CheckSum are NOT updated; the "
        "patched image no longer matches the vendor signature.",
        "Backup (.bak-YYYYMMDD) holds the exact original image; restore uses it.",
    ]


def select_build(data: bytes) -> dict:
    """Return the build profile matching this image (original or patched).

    Falls back to DEFAULT_BUILD when nothing matches so the caller can still
    emit a diagnostic report; the resulting state is then 'unknown'."""
    sha = sha256_bytes(data)
    for b in BUILDS:
        if sha == b["baseline_sha256"]:
            return b
    for b in BUILDS:
        off = b["expected_file_offset"]
        if data[off:off + len(PATCHED_BYTES)] == PATCHED_BYTES:
            reverted = bytearray(data)
            reverted[off:off + len(ORIGINAL_BYTES)] = ORIGINAL_BYTES
            if sha256_bytes(bytes(reverted)) == b["baseline_sha256"]:
                return b
    return DEFAULT_BUILD


activate_build(DEFAULT_BUILD)


# --------------------------------------------------------------------------- helpers

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_pe(data: bytes) -> dict:
    """Parse PE headers and section table (pure stdlib)."""
    if len(data) < 0x40 or data[:2] != b"MZ":
        raise ValueError("not an MZ image")
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    if pe + 24 > len(data) or data[pe:pe + 4] != b"PE\0\0":
        raise ValueError("missing PE signature")
    machine, nsec = struct.unpack_from("<HH", data, pe + 4)
    opt_size = struct.unpack_from("<H", data, pe + 20)[0]
    opt = pe + 24
    if opt + opt_size > len(data) or opt_size < 2:
        raise ValueError("optional header out of bounds")
    magic = struct.unpack_from("<H", data, opt)[0]
    if magic == 0x20B:  # PE32+
        image_base = struct.unpack_from("<Q", data, opt + 24)[0]
        checksum_off = opt + 64
    elif magic == 0x10B:  # PE32
        image_base = struct.unpack_from("<I", data, opt + 28)[0]
        checksum_off = opt + 64
    else:
        raise ValueError(f"unknown optional-header magic 0x{magic:x}")
    stored_checksum = struct.unpack_from("<I", data, checksum_off)[0]
    sec_off = opt + opt_size
    if sec_off + 40 * nsec > len(data):
        raise ValueError("section table out of bounds")
    sections = []
    for i in range(nsec):
        o = sec_off + 40 * i
        name_raw = data[o:o + 8]
        name = name_raw.split(b"\0", 1)[0].decode("ascii", "replace")
        vs, va, rs, rp = struct.unpack_from("<IIII", data, o + 8)
        characteristics = struct.unpack_from("<I", data, o + 36)[0]
        sections.append({
            "name": name,
            "virtual_size": vs,
            "virtual_address": va,
            "raw_size": rs,
            "raw_pointer": rp,
            "span": max(vs, rs),
            "characteristics": characteristics,
        })
    return {
        "pe_offset": pe,
        "machine": machine,
        "number_of_sections": nsec,
        "optional_header_size": opt_size,
        "magic": magic,
        "image_base": image_base,
        "stored_checksum": stored_checksum,
        "sections": sections,
    }


def pe_rva_to_offset(pe: dict, rva: int, size: int = 1) -> tuple[int, dict]:
    for s in pe["sections"]:
        va = s["virtual_address"]
        if va <= rva < va + s["span"]:
            if rva - va + size > s["raw_size"]:
                raise ValueError(
                    f"RVA 0x{rva:x} (+{size}) is not backed by raw data in "
                    f"section {s['name']}"
                )
            off = s["raw_pointer"] + (rva - va)
            return off, s
    raise ValueError(f"RVA 0x{rva:x} is not mapped by any section")


def running_processes(name: str = PROCESS_NAME) -> list[dict]:
    """Return matching running processes, via Toolhelp on Windows (fallback tasklist)."""
    if os.name != "nt":
        return []
    target = name.lower()
    found: list[dict] = []
    try:
        TH32CS_SNAPPROCESS = 0x00000002

        class PROCESSENTRY32W(ctypes.Structure):
            _fields_ = [
                ("dwSize", ctypes.c_ulong),
                ("cntUsage", ctypes.c_ulong),
                ("th32ProcessID", ctypes.c_ulong),
                ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
                ("th32ModuleID", ctypes.c_ulong),
                ("cntThreads", ctypes.c_ulong),
                ("th32ParentProcessID", ctypes.c_ulong),
                ("pcPriClassBase", ctypes.c_long),
                ("dwFlags", ctypes.c_ulong),
                ("szExeFile", ctypes.c_wchar * 260),
            ]

        k32 = ctypes.windll.kernel32
        k32.CreateToolhelp32Snapshot.restype = ctypes.c_void_p
        snap = k32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
        if snap and snap != ctypes.c_void_p(-1).value:
            try:
                entry = PROCESSENTRY32W()
                entry.dwSize = ctypes.sizeof(PROCESSENTRY32W)
                ok = k32.Process32FirstW(snap, ctypes.byref(entry))
                while ok:
                    if entry.szExeFile.lower() == target:
                        found.append({
                            "pid": int(entry.th32ProcessID),
                            "name": entry.szExeFile,
                        })
                    ok = k32.Process32NextW(snap, ctypes.byref(entry))
            finally:
                k32.CloseHandle(snap)
            return found
    except Exception:
        pass
    try:
        out = subprocess.run(
            ["tasklist", "/FI", f"IMAGENAME eq {name}", "/NH"],
            capture_output=True, text=True, timeout=15,
        ).stdout.lower()
        for line in out.splitlines():
            if target in line:
                found.append({"pid": None, "name": name, "raw": line.strip()})
    except Exception:
        pass
    return found


def default_target(raw_file: str | None, raw_positional: str | None) -> Path:
    raw = raw_file or raw_positional
    if raw:
        return Path(raw).expanduser().resolve()
    return DEFAULT_FILE


def inspect_image(data: bytes) -> dict:
    """Classify image state read-only. Never writes."""
    info: dict = {
        "sha256": sha256_bytes(data),
        "size": len(data),
        "baseline_sha256": BASELINE_SHA256,
        "baseline_size": BASELINE_SIZE,
        "target_va": f"0x{TARGET_VA:x}",
        "target_rva": f"0x{TARGET_RVA:x}",
        "expected_file_offset": f"0x{EXPECTED_FILE_OFFSET:x}",
        "expected_file_offset_dec": EXPECTED_FILE_OFFSET,
        "section_name": EXPECTED_SECTION_NAME,
        "original_bytes": ORIGINAL_BYTES.hex(),
        "patched_bytes": PATCHED_BYTES.hex(),
        "state": "unknown",
        "site_bytes": None,
        "file_offset": None,
        "file_offset_dec": None,
        "pe": None,
        "site_section": None,
        "reverted_sha256": None,
        "reverted_matches_baseline": None,
        "current_matches_baseline": None,
        "reasons": [],
    }
    info["current_matches_baseline"] = info["sha256"] == BASELINE_SHA256
    try:
        pe = parse_pe(data)
    except Exception as exc:  # noqa: BLE001
        info["reasons"].append(f"PE parse failed: {exc}")
        return info
    info["pe"] = {
        "pe_offset": pe["pe_offset"],
        "machine": f"0x{pe['machine']:x}",
        "magic": f"0x{pe['magic']:x}",
        "image_base": f"0x{pe['image_base']:x}",
        "number_of_sections": pe["number_of_sections"],
        "stored_checksum": f"0x{pe['stored_checksum']:x}",
        "sections": [
            {
                "name": s["name"],
                "virtual_address": f"0x{s['virtual_address']:x}",
                "virtual_size": s["virtual_size"],
                "raw_pointer": f"0x{s['raw_pointer']:x}",
                "raw_size": s["raw_size"],
            }
            for s in pe["sections"]
        ],
    }
    if pe["magic"] != 0x20B:
        info["reasons"].append(f"optional header magic is 0x{pe['magic']:x}, expected PE32+ 0x20b")
    if pe["image_base"] != IMAGE_BASE:
        info["reasons"].append(
            f"image base 0x{pe['image_base']:x} != expected 0x{IMAGE_BASE:x}"
        )
    if pe["number_of_sections"] != EXPECTED_SECTIONS:
        info["reasons"].append(
            f"section count {pe['number_of_sections']} != expected {EXPECTED_SECTIONS}"
        )
    try:
        off, sec = pe_rva_to_offset(pe, TARGET_RVA, len(ORIGINAL_BYTES))
    except Exception as exc:  # noqa: BLE001
        info["reasons"].append(f"RVA resolution failed: {exc}")
        return info
    info["file_offset"] = f"0x{off:x}"
    info["file_offset_dec"] = off
    info["site_section"] = sec["name"]
    if sec["name"] != EXPECTED_SECTION_NAME:
        info["reasons"].append(
            f"resolved section is {sec['name']!r}, expected {EXPECTED_SECTION_NAME!r}"
        )
    if off != EXPECTED_FILE_OFFSET:
        info["reasons"].append(
            f"resolved file offset 0x{off:x} != known 0x{EXPECTED_FILE_OFFSET:x}"
        )
    if len(data) < BASELINE_SIZE:
        info["reasons"].append(
            f"file size {len(data)} < baseline size {BASELINE_SIZE}"
        )
    cur = data[off:off + len(ORIGINAL_BYTES)]
    info["site_bytes"] = cur.hex()

    if cur == ORIGINAL_BYTES:
        if info["current_matches_baseline"]:
            info["state"] = "original"
        else:
            info["state"] = "unknown"
            info["reasons"].append(
                "site matches original prologue but whole-file SHA-256 does "
                "not match the known baseline"
            )
    elif cur == PATCHED_BYTES:
        reverted = bytearray(data)
        reverted[off:off + len(ORIGINAL_BYTES)] = ORIGINAL_BYTES
        rev_sha = sha256_bytes(bytes(reverted))
        info["reverted_sha256"] = rev_sha
        info["reverted_matches_baseline"] = rev_sha == BASELINE_SHA256
        if rev_sha == BASELINE_SHA256:
            info["state"] = "patched"
        else:
            info["state"] = "unknown"
            info["reasons"].append(
                "patched site bytes present but reverting them does not match "
                "the known baseline SHA-256 (unknown build or extra changes)"
            )
    else:
        info["state"] = "unknown"
        info["reasons"].append(
            f"site bytes {cur.hex()} match neither original {ORIGINAL_BYTES.hex()} "
            f"nor patched {PATCHED_BYTES.hex()}"
        )
    return info


def make_diff(off: int) -> list[dict]:
    return [
        {
            "file_offset": f"0x{off + i:x}",
            "file_offset_dec": off + i,
            "original_byte": ORIGINAL_BYTES[i:i + 1].hex(),
            "patched_byte": PATCHED_BYTES[i:i + 1].hex(),
        }
        for i in range(len(ORIGINAL_BYTES))
        if ORIGINAL_BYTES[i] != PATCHED_BYTES[i]
    ]


def base_report(action: str, path: Path, info: dict) -> dict:
    procs = running_processes()
    return {
        "action": action,
        "build": ACTIVE_BUILD["label"],
        "file": str(path),
        "timestamp": _dt.datetime.now().isoformat(timespec="seconds"),
        "state": info["state"],
        "sha256": info["sha256"],
        "size": info["size"],
        "baseline_sha256": BASELINE_SHA256,
        "baseline_size": BASELINE_SIZE,
        "target_va": info["target_va"],
        "target_rva": info["target_rva"],
        "section": info["site_section"],
        "file_offset": info["file_offset"],
        "file_offset_dec": info["file_offset_dec"],
        "site_bytes": info["site_bytes"],
        "original_bytes": info["original_bytes"],
        "patched_bytes": info["patched_bytes"],
        "reverted_sha256": info["reverted_sha256"],
        "reverted_matches_baseline": info["reverted_matches_baseline"],
        "current_matches_baseline": info["current_matches_baseline"],
        "pe": info["pe"],
        "reasons": info["reasons"],
        "process_running": bool(procs),
        "running_processes": procs,
        "authenticode_signature_updated": False,
        "pe_checksum_updated": False,
        "notes": NOTES,
    }


def read_file(path: Path) -> bytes:
    with open(path, "rb") as f:
        return f.read()


def emit(report: dict, args, exit_code: int) -> int:
    text = json.dumps(report, indent=2)
    if getattr(args, "report", None):
        rp = Path(args.report)
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(text + "\n", encoding="utf-8")
        report_out = dict(report)
        report_out["report_path"] = str(rp)
        text = json.dumps(report_out, indent=2)
    print(text)
    return exit_code


# --------------------------------------------------------------------------- commands

def cmd_check(args) -> int:
    path = default_target(args.file, args.positional)
    if not path.is_file():
        rep = {"action": "check", "file": str(path), "error": "file not found"}
        return emit(rep, args, 2)
    data = read_file(path)
    activate_build(select_build(data))
    info = inspect_image(data)
    rep = base_report("check", path, info)
    rep["result"] = info["state"]
    code = 0 if info["state"] in ("original", "patched") else 2
    return emit(rep, args, code)


def cmd_apply(args) -> int:
    path = default_target(args.file, args.positional)
    if not path.is_file():
        rep = {"action": "apply", "file": str(path), "error": "file not found"}
        return emit(rep, args, 2)
    data = read_file(path)
    activate_build(select_build(data))
    info = inspect_image(data)
    rep = base_report("apply", path, info)
    rep["before_sha256"] = info["sha256"]
    rep["after_sha256"] = info["sha256"]
    rep["diff"] = make_diff(EXPECTED_FILE_OFFSET)

    if info["state"] == "unknown":
        rep["result"] = "refused_unknown_build"
        rep["error"] = (
            "target does not match known original baseline or validated patched "
            "state; refusing to patch"
        )
        return emit(rep, args, 2)

    suffix = args.suffix or ("bak-" + _dt.datetime.now().strftime("%Y%m%d"))
    backup = path.with_name(path.name + "." + suffix)
    rep["backup"] = str(backup)

    if info["state"] == "patched":
        rep["result"] = "already_patched"
        rep["backup_exists"] = backup.exists()
        if backup.exists():
            rep["backup_sha256"] = sha256_file(backup)
            rep["backup_matches_baseline"] = rep["backup_sha256"] == BASELINE_SHA256
        return emit(rep, args, 0)

    if rep["process_running"]:
        rep["result"] = "refused_process_running"
        rep["error"] = (
            f"{PROCESS_NAME} is running (pid(s): "
            f"{[p.get('pid') for p in rep['running_processes']]}); close it first"
        )
        return emit(rep, args, 2)

    # backup: create or reuse a valid baseline backup, verify SHA-256 before write
    if backup.exists():
        bsha = sha256_file(backup)
        if bsha != BASELINE_SHA256 or bsha != info["sha256"]:
            rep["result"] = "refused_backup_mismatch"
            rep["error"] = (
                f"backup {backup} exists but its SHA-256 {bsha} does not match "
                f"the current original image {info['sha256']}"
            )
            return emit(rep, args, 2)
        rep["backup_sha256"] = bsha
        rep["backup_reused"] = True
    else:
        shutil.copy2(path, backup)
        bsha = sha256_file(backup)
        if bsha != info["sha256"]:
            rep["result"] = "refused_backup_verification_failed"
            rep["error"] = (
                f"backup SHA-256 {bsha} != current file SHA-256 {info['sha256']}; "
                "target untouched"
            )
            return emit(rep, args, 2)
        rep["backup_sha256"] = bsha
        rep["backup_reused"] = False

    # in-memory patch + verification before touching disk
    patched = bytearray(data)
    off = int(info["file_offset"], 16)
    patched[off:off + len(PATCHED_BYTES)] = PATCHED_BYTES
    post = inspect_image(bytes(patched))
    if post["state"] != "patched":
        rep["result"] = "refused_internal_verification_failed"
        rep["error"] = (
            "in-memory patched image failed classification (reverted baseline "
            f"match={post['reverted_matches_baseline']}); target untouched"
        )
        rep["reasons"] = post["reasons"]
        return emit(rep, args, 2)
    rep["expected_patched_sha256"] = post["sha256"]

    # write in place to preserve ACLs/attributes
    with open(path, "r+b") as f:
        f.seek(off)
        f.write(PATCHED_BYTES)
        f.flush()
        os.fsync(f.fileno())

    after_data = read_file(path)
    after = inspect_image(after_data)
    rep["after_sha256"] = after["sha256"]
    rep["after_state"] = after["state"]
    rep["reverted_sha256"] = after["reverted_sha256"]
    rep["reverted_matches_baseline"] = after["reverted_matches_baseline"]
    rep["diff"] = make_diff(off)
    rep["site_bytes_after"] = after["site_bytes"]
    rep["backup_sha256_after"] = sha256_file(backup)

    if after["state"] == "patched" and rep["after_sha256"] == rep["expected_patched_sha256"]:
        rep["result"] = "patched"
        return emit(rep, args, 0)
    rep["result"] = "error_postwrite_verification_failed"
    rep["error"] = (
        f"post-write state={after['state']} sha256={after['sha256']} did not "
        "match expected patched image; restore from backup"
    )
    return emit(rep, args, 2)


def cmd_verify(args) -> int:
    path = default_target(args.file, args.positional)
    if not path.is_file():
        rep = {"action": "verify", "file": str(path), "error": "file not found"}
        return emit(rep, args, 2)
    data = read_file(path)
    activate_build(select_build(data))
    info = inspect_image(data)
    rep = base_report("verify", path, info)
    rep["diff"] = make_diff(EXPECTED_FILE_OFFSET)
    ok = (
        info["state"] == "patched"
        and info["site_bytes"] == PATCHED_BYTES.hex()
        and info["reverted_matches_baseline"] is True
    )
    rep["verified_patched"] = ok
    rep["result"] = "PASS" if ok else "FAIL"
    rep["ok"] = ok
    rep["unchanged_rest_matches_baseline"] = bool(info["reverted_matches_baseline"])
    rep["patched_sha256"] = info["sha256"]
    rep["reverted_sha256"] = info["reverted_sha256"]
    return emit(rep, args, 0 if ok else 1)


def find_backup(path: Path, raw_backup: str | None) -> Path:
    if raw_backup:
        b = Path(raw_backup).expanduser().resolve()
        if not b.is_file():
            raise FileNotFoundError(f"backup not found: {b}")
        return b
    # only this patcher's dated backups: ignore the AVX2 patcher's
    # "<name>.bak-avx2-YYYYMMDD" backups, which hold a different image
    candidates = sorted(
        (p for p in path.parent.glob(path.name + ".bak-*")
         if not p.name.startswith(path.name + ".bak-avx2-")),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not candidates:
        raise FileNotFoundError(
            f"no {path.name}.bak-* backup found next to {path}"
        )
    return candidates[0]


def cmd_restore(args) -> int:
    path = default_target(args.file, args.positional)
    if not path.is_file():
        rep = {"action": "restore", "file": str(path), "error": "file not found"}
        return emit(rep, args, 2)
    try:
        backup = find_backup(path, args.backup)
    except FileNotFoundError as exc:
        rep = {"action": "restore", "file": str(path), "error": str(exc)}
        return emit(rep, args, 2)

    bdata = read_file(backup)
    cur_data = read_file(path)
    activate_build(select_build(cur_data))
    binfo = inspect_image(bdata)
    cinfo = inspect_image(cur_data)
    rep = base_report("restore", path, cinfo)
    rep["backup"] = str(backup)
    rep["backup_sha256"] = binfo["sha256"]
    rep["backup_state"] = binfo["state"]
    rep["before_sha256"] = cinfo["sha256"]

    if binfo["state"] != "original" or binfo["sha256"] != BASELINE_SHA256:
        rep["result"] = "refused_invalid_backup"
        rep["error"] = (
            f"backup {backup} is not a validated original baseline "
            f"(state={binfo['state']}, sha256={binfo['sha256']}); refusing"
        )
        rep["reasons"] = binfo["reasons"]
        return emit(rep, args, 2)

    if rep["process_running"]:
        rep["result"] = "refused_process_running"
        rep["error"] = (
            f"{PROCESS_NAME} is running (pid(s): "
            f"{[p.get('pid') for p in rep['running_processes']]}); close it first"
        )
        return emit(rep, args, 2)

    if cinfo["state"] == "original" and cinfo["sha256"] == BASELINE_SHA256:
        rep["result"] = "already_original"
        rep["after_sha256"] = cinfo["sha256"]
        rep["restored_matches_baseline"] = True
        return emit(rep, args, 0)

    # restore in place (r+b) to preserve ACLs/attributes
    with open(path, "r+b") as f:
        f.seek(0)
        f.write(bdata)
        f.truncate()
        f.flush()
        os.fsync(f.fileno())

    after_data = read_file(path)
    after = inspect_image(after_data)
    rep["after_sha256"] = after["sha256"]
    rep["after_state"] = after["state"]
    rep["restored_matches_baseline"] = (
        after["sha256"] == BASELINE_SHA256 and after["state"] == "original"
    )
    rep["site_bytes_after"] = after["site_bytes"]
    if rep["restored_matches_baseline"]:
        rep["result"] = "restored"
        return emit(rep, args, 0)
    rep["result"] = "error_postrestore_verification_failed"
    rep["error"] = (
        f"post-restore sha256 {after['sha256']} (state={after['state']}) does "
        "not match baseline"
    )
    return emit(rep, args, 2)


# --------------------------------------------------------------------------- CLI

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="patch_scene_2027_license.py",
        description=(
            "Reversible offline licence-gate patcher for FARO SCENE 2027 "
            "SCENE.exe (2027.0.2.18133 sub_1400bf270 / 2027.0.1.17980 "
            "sub_1400bf260 -> mov eax,1; ret). Output is JSON."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    def add_common(sp):
        sp.add_argument("positional", nargs="?", help="target SCENE.exe path (optional)")
        sp.add_argument("--file", help="target SCENE.exe path (default: installed 2027 SCENE.exe)")
        sp.add_argument("--json", action="store_true", help="JSON output (always JSON)")
        sp.add_argument("--report", help="also write the JSON report to this path")

    c = sub.add_parser("check", help="inspect target state (read-only)")
    add_common(c)
    c.set_defaults(func=cmd_check)

    a = sub.add_parser("apply", help="backup then patch target in place (idempotent)")
    add_common(a)
    a.add_argument("--suffix", help="backup suffix (default bak-YYYYMMDD)")
    a.set_defaults(func=cmd_apply)

    v = sub.add_parser("verify", help="verify exact expected patched bytes vs baseline")
    add_common(v)
    v.set_defaults(func=cmd_verify)

    r = sub.add_parser("restore", help="restore target from validated baseline backup")
    add_common(r)
    r.add_argument("--backup", help="explicit backup path (default: newest <file>.bak-*)")
    r.set_defaults(func=cmd_restore)
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if args.file and args.positional:
        print(json.dumps({
            "error": "give either positional path or --file, not both",
        }, indent=2))
        return 2
    return int(args.func(args) or 0)


if __name__ == "__main__":
    sys.exit(main())
