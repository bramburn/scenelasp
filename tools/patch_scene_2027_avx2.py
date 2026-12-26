#!/usr/bin/env python3
"""patch_scene_2027_avx2.py - reversible bypass of FARO SCENE 2027's AVX2
startup popup ("The processor of this computer does not support the AVX2
instruction set, which SCENE requires.").

Pure Python standard library. No third-party packages, no network access.
Nothing is executed from the FARO package; this only edits one byte on disk.

WHAT THE GATE IS (observed, see docs-rea/avx2-gate-bypass-2027.md)
----------------------------------------------------------------
SCENE.exe!CAppApp::InitInstance (sub_140019ef0):

    0x14001a82e  ff 15 ec 55 25 00   call [iQLib!HardwareCheck::startCollecting]
    0x14001a834  ff 15 ee 55 25 00   call [iQLib!HardwareCheck::isAvx2Supported]
    0x14001a83a  84 c0               test al, al
    0x14001a83c  75 65               jnz  0x14001a8a3   <-- "AVX2 present" path
    ...fallthrough: MessageBoxW(0, L"The processor ... AVX2 ...", L"SCENE",
                                MB_ICONERROR); InitInstance returns 0 -> exit

iQLib.dll!?isAvx2Supported@HardwareCheck@iQ@@YA_NXZ (VA 0x180412e80) is exactly
    return IsProcessorFeaturePresent(40 /*PF_AVX2_INSTRUCTIONS_AVAILABLE*/) != 0;

THE PATCH
---------
One byte: the conditional branch becomes unconditional.

    RVA 0x1A83C  (VA 0x14001A83C), .text, file offset 0x19C3C
    75 65  (jnz +0x65)   ->   EB 65  (jmp +0x65)

The call to isAvx2Supported still runs, so hardware logging/diagnostics keep
their truthful values; only the abort branch is removed. iQLib.dll is NOT
patched. Exactly one byte differs from the input image.

WHY YOU SHOULD PROBE FIRST
--------------------------
The gate exists because SCENE's kernels use AVX2 unconditionally. If the OS
really cannot context-switch YMM state, removing the gate turns a clean error
dialog into an illegal-instruction crash later. Run
`python tools/probe_avx2_windows.py --exec-test` on the affected host first:
only bypass when it reports that a real AVX2 instruction executed OK.

BUILD MATCHING
--------------
The site is located through the PE section table (never a blind offset) and
confirmed by a 14-byte context signature, by decoding both rip-relative call
targets to the expected iQLib IAT slots, by resolving those slots to the
import-by-name symbols (?startCollecting@HardwareCheck@iQ@@YAXXZ and
?isAvx2Supported@HardwareCheck@iQ@@YA_NXZ), and by the branch-target prologue.
Two build profiles are carried (2027.0.2.18133 and 2027.0.1.17980); they differ
only in the two RIP-relative IAT displacements, the branch instruction and its
target are identical. That makes the patcher work on the vendor image and the
licence-patched image of either build without pinning a single hash.
Before/after SHA-256 are always recorded.

Commands:
    check   --file PATH [--report OUT]
    apply   --file PATH [--report OUT] [--suffix bak-avx2-YYYYMMDD]
    verify  --file PATH [--report OUT]
    restore --file PATH [--backup PATH] [--report OUT]

PATH defaults to the installed 2027.0.2.18133 SCENE.exe; a positional path also works.
Output is always JSON. Exit 0 = ok, 1 = verification/state failure,
2 = refused (unknown build, running process, bad input).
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

DEFAULT_TARGET = r"C:/Program Files/FARO/SCENE/2027.0.2.18133/SCENE.exe"
PROCESS_NAME = "SCENE.exe"

IMAGE_BASE = 0x140000000
EXPECTED_SIZE = 6_115_200
EXPECTED_SECTIONS = 7
EXPECTED_SECTION = ".text"

TARGET_RVA = 0x1A83C
EXPECTED_OFFSET = 0x19C3C
CONTEXT_BACK = 14  # call1(6)+call2(6)+test al,al(2)
CONTEXT_LEN = CONTEXT_BACK + 2  # 16 bytes including the 2 branch bytes
OP_ORIGINAL = 0x75  # jnz rel8
OP_PATCHED = 0xEB  # jmp rel8
BRANCH_DISP = 0x65
BRANCH_TARGET_RVA = TARGET_RVA + 2 + BRANCH_DISP  # 0x1A8A3
BRANCH_TARGET_PROLOGUE = bytes.fromhex("488b0d")  # mov rcx,[rip+...]

EXPECTED_SYMBOLS = {
    "startCollecting": "?startCollecting@HardwareCheck@iQ@@YAXXZ",
    "isAvx2Supported": "?isAvx2Supported@HardwareCheck@iQ@@YA_NXZ",
}

# Per-build gate context + IAT slot map. Both builds share the branch
# instruction (75 65 at RVA 0x1A83C) and its target; only the two RIP-relative
# IAT displacements moved between 2027.0.1.17980 and 2027.0.2.18133.
PROFILES = [
    {
        "label": "2027.0.2.18133",
        "context_original": bytes.fromhex("ff15f4552500ff15f655250084c07565"),
        "context_patched": bytes.fromhex("ff15f4552500ff15f655250084c0eb65"),
        "iat_start_collecting": 0x26FE28,
        "iat_is_avx2_supported": 0x26FE30,
    },
    {
        "label": "2027.0.1.17980",
        "context_original": bytes.fromhex("ff15ec552500ff15ee55250084c07565"),
        "context_patched": bytes.fromhex("ff15ec552500ff15ee55250084c0eb65"),
        "iat_start_collecting": 0x26FE20,
        "iat_is_avx2_supported": 0x26FE28,
    },
]

KNOWN_SHA256 = {
    "cd10349aa89d2cb4fe69ed3dd443e4b11fec40e8bb4ef513798dff3c7c172977":
        "vendor original 2027.0.2.18133",
    "6f067e03cd4f9b7c84b58ba6b0620f7bcdc146966b4ba3153d69d9a764e5ddcd":
        "2027.0.2.18133 with the licence-gate patch applied",
    "e5c62fc74f7332b15b624349593221630acadce33b5176d74dfd824350301d66":
        "2027.0.2.18133 with licence-gate + AVX2 patches applied",
    "683d4ca48e5924b8d19c48079706b2294206616597c478a53489bd521aa360b8":
        "2027.0.2.18133 with the AVX2 patch only",
    "e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf":
        "vendor original 2027.0.1.17980",
    "6e0764fe4903570cc1ef84b79c5bd5331c8b04f6c5da86a9bbe2660d3eab1ece":
        "2027.0.1.17980 with the licence-gate patch applied",
}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_pe(data: bytes) -> dict:
    if data[:2] != b"MZ":
        raise ValueError("not an MZ image")
    pe_off = struct.unpack_from("<I", data, 0x3C)[0]
    if data[pe_off:pe_off + 4] != b"PE\0\0":
        raise ValueError("missing PE signature")
    machine, nsec = struct.unpack_from("<HH", data, pe_off + 4)
    opt_size = struct.unpack_from("<H", data, pe_off + 20)[0]
    opt = pe_off + 24
    magic = struct.unpack_from("<H", data, opt)[0]
    if magic != 0x20B:
        raise ValueError("not PE32+ (magic %#x)" % magic)
    base = struct.unpack_from("<Q", data, opt + 24)[0]
    sections = []
    for i in range(nsec):
        o = opt + opt_size + i * 40
        name = data[o:o + 8].rstrip(b"\0").decode("ascii", "replace")
        vsize, va, rawsize, rawoff = struct.unpack_from("<IIII", data, o + 8)
        sections.append(dict(name=name, va=va, vsize=vsize,
                             rawoff=rawoff, rawsize=rawsize))
    return dict(machine=machine, nsec=nsec, image_base=base, sections=sections)


def rva_to_offset(pe: dict, rva: int) -> tuple[int, dict]:
    for s in pe["sections"]:
        if s["va"] <= rva < s["va"] + max(s["vsize"], s["rawsize"]):
            off = s["rawoff"] + (rva - s["va"])
            return off, s
    raise ValueError("RVA %#x not in any section" % rva)


def running_processes(name: str = PROCESS_NAME) -> list[dict]:
    """Best-effort process check; refuses to write while SCENE is running."""
    out: list[dict] = []
    try:
        import ctypes.wintypes as wt

        TH32CS_SNAPPROCESS = 0x2

        class PROCESSENTRY32W(ctypes.Structure):
            _fields_ = [("dwSize", wt.DWORD),
                        ("cntUsage", wt.DWORD),
                        ("th32ProcessID", wt.DWORD),
                        ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
                        ("th32ModuleID", wt.DWORD),
                        ("cntThreads", wt.DWORD),
                        ("th32ParentProcessID", wt.DWORD),
                        ("pcPriClassBase", ctypes.c_long),
                        ("dwFlags", wt.DWORD),
                        ("szExeFile", ctypes.c_wchar * 260)]

        k = ctypes.WinDLL("kernel32", use_last_error=True)
        snap = k.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
        if snap == ctypes.c_void_p(-1).value:
            raise OSError("CreateToolhelp32Snapshot failed")
        try:
            e = PROCESSENTRY32W()
            e.dwSize = ctypes.sizeof(e)
            if k.Process32FirstW(snap, ctypes.byref(e)):
                while True:
                    if e.szExeFile.lower() == name.lower():
                        out.append(dict(pid=int(e.th32ProcessID),
                                        name=e.szExeFile))
                    if not k.Process32NextW(snap, ctypes.byref(e)):
                        break
        finally:
            k.CloseHandle(snap)
        return out
    except Exception:
        pass
    try:
        p = subprocess.run(["tasklist", "/FI", "IMAGENAME eq " + name, "/FO",
                            "CSV", "/NH"], capture_output=True, text=True,
                           timeout=20)
        for line in (p.stdout or "").splitlines():
            parts = [x.strip('"') for x in line.split('","')]
            if parts and parts[0].lower() == name.lower():
                out.append(dict(pid=int(parts[1]), name=parts[0]))
    except Exception:
        pass
    return out


def read_import_name(data: bytes, slot_rva: int):
    """Resolve an unbound PE32+ IAT slot RVA to its import-by-name symbol."""
    pe = parse_pe(data)
    try:
        off, _ = rva_to_offset(pe, slot_rva)
    except ValueError:
        return None
    ptr = struct.unpack_from("<Q", data, off)[0]
    if ptr == 0:
        return None
    try:
        noff, _ = rva_to_offset(pe, ptr & 0x7FFFFFFF)
    except ValueError:
        return None
    raw = data[noff + 2: noff + 2 + 200]
    return raw.split(b"\0", 1)[0].decode("ascii", "replace")



def inspect_image(data: bytes) -> dict:
    """Classify the image and the patch site. Raises on unknown builds."""
    info: dict = {"size": len(data), "sha256": sha256_bytes(data)}
    info["known_build"] = KNOWN_SHA256.get(info["sha256"])
    pe = parse_pe(data)
    info["image_base"] = hex(pe["image_base"])
    info["sections"] = pe["nsec"]
    if pe["image_base"] != IMAGE_BASE:
        raise ValueError("unexpected image base %s" % hex(pe["image_base"]))
    if pe["nsec"] != EXPECTED_SECTIONS:
        raise ValueError("unexpected section count %d" % pe["nsec"])
    if len(data) != EXPECTED_SIZE:
        raise ValueError("unexpected size %d" % len(data))

    off, sec = rva_to_offset(pe, TARGET_RVA)
    info["section"] = sec["name"]
    info["rva"] = hex(TARGET_RVA)
    info["va"] = hex(IMAGE_BASE + TARGET_RVA)
    info["file_offset"] = hex(off)
    info["file_offset_dec"] = off
    if sec["name"] != EXPECTED_SECTION or off != EXPECTED_OFFSET:
        raise ValueError("site landed in %s at %#x (expected .text %#x)"
                         % (sec["name"], off, EXPECTED_OFFSET))

    ctx = data[off - CONTEXT_BACK: off + 2]
    info["context_hex"] = ctx.hex(" ")
    profile = None
    state = None
    for cand in PROFILES:
        if ctx == cand["context_original"]:
            profile, state = cand, "original"
            break
        if ctx == cand["context_patched"]:
            profile, state = cand, "patched"
            break
    if profile is None:
        raise ValueError("AVX2 gate context does not match any known build:\n"
                         "  found %s\n  expected one of %s"
                         % (ctx.hex(" "),
                            ", ".join(p["context_original"].hex(" ")
                                      for p in PROFILES)))
    info["profile"] = profile["label"]
    info["state"] = state
    info["site_bytes"] = data[off:off + 2].hex(" ")

    # decode the two rip-relative indirect calls, confirm the IAT slots and
    # resolve the import-by-name thunk to the expected iQLib symbol
    calls = []
    for delta, expect, label in (
            (-14, profile["iat_start_collecting"], "startCollecting"),
            (-8, profile["iat_is_avx2_supported"], "isAvx2Supported")):
        p = off + delta
        if data[p:p + 2] != b"\xff\x15":
            raise ValueError("expected FF15 call at %#x" % p)
        disp = struct.unpack_from("<i", data, p + 2)[0]
        next_rva = TARGET_RVA + delta + 6
        slot = next_rva + disp
        symbol_name = read_import_name(data, slot)
        calls.append(dict(site=hex(IMAGE_BASE + p), iat_slot=hex(slot),
                          expected=hex(expect), symbol=label,
                          import_name=symbol_name,
                          matches=(slot == expect
                                   and symbol_name == EXPECTED_SYMBOLS[label])))
        if slot != expect:
            raise ValueError("%s call resolves to IAT %#x, expected %#x"
                             % (label, slot, expect))
        if symbol_name != EXPECTED_SYMBOLS[label]:
            raise ValueError("%s IAT slot %#x names %r, expected %r"
                             % (label, slot, symbol_name,
                                EXPECTED_SYMBOLS[label]))
    info["calls"] = calls

    toff, _ = rva_to_offset(pe, BRANCH_TARGET_RVA)
    info["branch_target_va"] = hex(IMAGE_BASE + BRANCH_TARGET_RVA)
    info["branch_target_bytes"] = data[toff:toff + 3].hex(" ")
    if data[toff:toff + 3] != BRANCH_TARGET_PROLOGUE:
        raise ValueError("branch target prologue mismatch at %#x" % toff)

    reverted = bytearray(data)
    reverted[off] = OP_ORIGINAL
    info["reverted_sha256"] = sha256_bytes(bytes(reverted))
    info["reverted_known_build"] = KNOWN_SHA256.get(info["reverted_sha256"])
    return info


def find_backup(path: Path, raw: str | None) -> Path:
    if raw:
        p = Path(raw)
        if not p.is_file():
            raise ValueError("backup not found: %s" % p)
        return p
    cands = sorted(path.parent.glob(path.name + ".bak-avx2-*"))
    if not cands:
        raise ValueError("no %s.bak-avx2-* backup next to the target" % path.name)
    return cands[-1]


def emit(report: dict, args, code: int) -> int:
    text = json.dumps(report, indent=1, sort_keys=True)
    print(text)
    if getattr(args, "report", None):
        Path(args.report).write_text(text + "\n", encoding="utf-8")
    return code


def base_report(action: str, path: Path, info: dict) -> dict:
    return dict(
        action=action,
        target=str(path),
        utc=_dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        patch="AVX2 startup gate: jnz->jmp (1 byte)",
        rva=info.get("rva"), va=info.get("va"),
        file_offset=info.get("file_offset"), section=info.get("section"),
        authenticode_signature_updated=False,
        pe_checksum_updated=False,
        iqlib_patched=False,
    )


def load(path: Path) -> tuple[bytes, dict]:
    data = path.read_bytes()
    return data, inspect_image(data)


def write_one_byte(path: Path, off: int, value: int) -> None:
    with open(path, "r+b") as fh:
        fh.seek(off)
        fh.write(bytes([value]))
        fh.flush()
        os.fsync(fh.fileno())


# --------------------------------------------------------------------------
# commands
# --------------------------------------------------------------------------

def cmd_check(args) -> int:
    path = Path(args.file or args.positional or DEFAULT_TARGET)
    try:
        data, info = load(path)
    except Exception as exc:
        return emit(dict(action="check", target=str(path),
                         result="refused_unknown_build", error=str(exc)), args, 2)
    rep = base_report("check", path, info)
    rep.update(info)
    rep["running_processes"] = running_processes()
    rep["result"] = "ok"
    return emit(rep, args, 0)


def cmd_apply(args) -> int:
    path = Path(args.file or args.positional or DEFAULT_TARGET)
    try:
        data, info = load(path)
    except Exception as exc:
        return emit(dict(action="apply", target=str(path),
                         result="refused_unknown_build", error=str(exc)), args, 2)
    rep = base_report("apply", path, info)
    rep.update(info)

    procs = running_processes()
    rep["running_processes"] = procs
    if procs:
        rep["result"] = "refused_scene_running"
        return emit(rep, args, 2)

    off = int(info["file_offset"], 16)
    if info["state"] == "patched":
        rep["result"] = "already_patched"
        rep["before_sha256"] = info["sha256"]
        rep["after_sha256"] = info["sha256"]
        return emit(rep, args, 0)

    suffix = args.suffix or ("bak-avx2-" + _dt.date.today().strftime("%Y%m%d"))
    backup = path.with_name(path.name + "." + suffix)
    rep["before_sha256"] = info["sha256"]
    rep["backup"] = str(backup)
    if backup.exists():
        if sha256_bytes(backup.read_bytes()) != info["sha256"]:
            rep["result"] = "refused_backup_exists_with_different_content"
            return emit(rep, args, 2)
        rep["backup_reused"] = True
    else:
        shutil.copy2(path, backup)
        rep["backup_reused"] = False
    bsha = sha256_bytes(backup.read_bytes())
    rep["backup_sha256"] = bsha
    if bsha != info["sha256"]:
        rep["result"] = "refused_backup_hash_mismatch"
        return emit(rep, args, 2)

    patched = bytearray(data)
    patched[off] = OP_PATCHED
    after_expected = sha256_bytes(bytes(patched))
    write_one_byte(path, off, OP_PATCHED)

    newdata = path.read_bytes()
    rep["after_sha256"] = sha256_bytes(newdata)
    rep["after_matches_expected"] = rep["after_sha256"] == after_expected
    diff = [i for i in range(len(data)) if data[i] != newdata[i]]
    rep["changed_byte_offsets"] = [hex(i) for i in diff]
    rep["changed_byte_count"] = len(diff)
    rep["byte_diff"] = [dict(offset=hex(i), before="%02x" % data[i],
                             after="%02x" % newdata[i]) for i in diff]
    rep["backup_sha256_after_write"] = sha256_bytes(backup.read_bytes())
    ok = (rep["after_matches_expected"] and diff == [off]
          and newdata[off] == OP_PATCHED)
    rep["result"] = "patched" if ok else "failed_post_write_verification"
    return emit(rep, args, 0 if ok else 1)


def cmd_verify(args) -> int:
    path = Path(args.file or args.positional or DEFAULT_TARGET)
    try:
        data, info = load(path)
    except Exception as exc:
        return emit(dict(action="verify", target=str(path), result="FAIL",
                         error=str(exc)), args, 2)
    rep = base_report("verify", path, info)
    rep.update(info)
    off = int(info["file_offset"], 16)
    checks = {
        "site_is_jmp": data[off] == OP_PATCHED,
        "displacement_unchanged": data[off + 1] == BRANCH_DISP,
        "context_matches_patched":
            data[off - CONTEXT_BACK:off + 2]
            == next(p for p in PROFILES
                    if p["label"] == info["profile"])["context_patched"],
        "state_patched": info["state"] == "patched",
    }
    try:
        backup = find_backup(path, getattr(args, "backup", None))
        bdata = backup.read_bytes()
        rep["backup"] = str(backup)
        rep["backup_sha256"] = sha256_bytes(bdata)
        checks["reverted_equals_backup"] = (
            info["reverted_sha256"] == rep["backup_sha256"])
        bdiff = [i for i in range(min(len(bdata), len(data)))
                 if bdata[i] != data[i]]
        rep["changed_byte_offsets_vs_backup"] = [hex(i) for i in bdiff]
        checks["exactly_one_byte_vs_backup"] = bdiff == [off]
    except Exception as exc:
        rep["backup"] = None
        rep["backup_note"] = str(exc)
    rep["checks"] = checks
    rep["ok"] = all(checks.values())
    rep["result"] = "PASS" if rep["ok"] else "FAIL"
    return emit(rep, args, 0 if rep["ok"] else 1)


def cmd_restore(args) -> int:
    path = Path(args.file or args.positional or DEFAULT_TARGET)
    try:
        data, info = load(path)
    except Exception as exc:
        return emit(dict(action="restore", target=str(path),
                         result="refused_unknown_build", error=str(exc)), args, 2)
    rep = base_report("restore", path, info)
    rep.update(info)
    procs = running_processes()
    rep["running_processes"] = procs
    if procs:
        rep["result"] = "refused_scene_running"
        return emit(rep, args, 2)
    try:
        backup = find_backup(path, args.backup)
    except Exception as exc:
        rep["result"] = "refused_no_backup"
        rep["error"] = str(exc)
        return emit(rep, args, 2)
    bdata = backup.read_bytes()
    bsha = sha256_bytes(bdata)
    rep["backup"] = str(backup)
    rep["backup_sha256"] = bsha
    rep["before_sha256"] = info["sha256"]
    try:
        binfo = inspect_image(bdata)
    except Exception as exc:
        rep["result"] = "refused_backup_not_a_recognised_image"
        rep["error"] = str(exc)
        return emit(rep, args, 2)
    if binfo["state"] != "original":
        rep["result"] = "refused_backup_not_original_at_site"
        return emit(rep, args, 2)
    diff = [i for i in range(min(len(bdata), len(data)))
            if bdata[i] != data[i]]
    off = int(info["file_offset"], 16)
    rep["changed_byte_offsets_vs_backup"] = [hex(i) for i in diff]
    if len(bdata) != len(data) or diff not in ([], [off]):
        rep["result"] = "refused_backup_differs_beyond_the_patch_site"
        return emit(rep, args, 2)
    if info["state"] == "original":
        rep["result"] = "already_original"
        rep["after_sha256"] = info["sha256"]
        return emit(rep, args, 0)
    write_one_byte(path, off, OP_ORIGINAL)
    newdata = path.read_bytes()
    rep["after_sha256"] = sha256_bytes(newdata)
    rep["restored_matches_backup"] = rep["after_sha256"] == bsha
    rep["result"] = ("restored" if rep["restored_matches_backup"]
                     else "failed_post_restore_verification")
    return emit(rep, args, 0 if rep["restored_matches_backup"] else 1)


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn, helptext in (
        ("check", cmd_check, "report site state without writing"),
        ("apply", cmd_apply, "back up and flip jnz->jmp (1 byte)"),
        ("verify", cmd_verify, "verify the patched site and the 1-byte diff"),
        ("restore", cmd_restore, "restore the original opcode from backup"),
    ):
        sp = sub.add_parser(name, help=helptext)
        sp.add_argument("positional", nargs="?", help="target SCENE.exe path")
        sp.add_argument("--file", help="target SCENE.exe path")
        sp.add_argument("--json", action="store_true",
                        help="JSON output (always JSON)")
        sp.add_argument("--report", help="also write the JSON report here")
        if name == "apply":
            sp.add_argument("--suffix", help="backup suffix (default bak-avx2-YYYYMMDD)")
        if name in ("restore", "verify"):
            sp.add_argument("--backup", help="explicit backup path")
        sp.set_defaults(func=fn)
    return ap


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())