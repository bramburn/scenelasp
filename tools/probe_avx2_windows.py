#!/usr/bin/env python3
"""
probe_avx2_windows.py - read-only AVX2 / OS-feature probe for FARO SCENE's
"processor ... does not support the AVX2 instruction set" startup gate.

Why this exists
---------------
SCENE.exe (CAppApp::InitInstance, sub_140019ef0) calls
iQLib.dll!iQ::HardwareCheck::isAvx2Supported(), which is exactly:

    return IsProcessorFeaturePresent(40 /* PF_AVX2_INSTRUCTIONS_AVAILABLE */) != 0;

If that returns FALSE, SCENE shows MessageBoxW(..., MB_ICONERROR) and aborts
startup - even on a CPU that physically has AVX2. This probe reports what the
OS tells user mode, so you can tell "OS flag quirk" from "AVX2 really unusable".

Safety
------
* DEFAULT MODE IS PURE READ-ONLY. No code is executed, nothing is written,
  no registry is modified, no network access, no third-party packages.
  It only calls IsProcessorFeaturePresent / RtlGetVersion, reads the
  always-mapped KUSER_SHARED_DATA page, and reads two registry values.
* --exec-test is OPT-IN and runs machine code (CPUID / XGETBV / one AVX2
  instruction) in a SHORT-LIVED CHILD PROCESS. If the CPU or OS cannot execute
  AVX2, the child dies with an exception code; this parent survives and reports
  it. The child allocates one private RWX page, runs 3 tiny stubs, frees it.
  Some AV/EDR products flag RWX allocation - that is expected, not malware.
* Nothing here touches FARO files, the SCENE installation, or any DLL from the
  package. It is a standalone diagnostic.

Usage
-----
    python probe_avx2_windows.py                     # read-only report
    python probe_avx2_windows.py --json              # machine-readable
    python probe_avx2_windows.py --exec-test         # + isolated CPUID/XGETBV/AVX2 test
    python probe_avx2_windows.py --exec-test --report C:\\temp\\avx2-probe.json

Requires: Windows, Python 3.6+ (stdlib only). The --exec-test stubs need
64-bit Python on x64 Windows; 32-bit Python still gets the read-only report.

Correct PF numbering (winnt.h) - note 36 is NOT XSAVE:
    17 PF_XSAVE_ENABLED                 36 PF_SSSE3_INSTRUCTIONS_AVAILABLE
    39 PF_AVX_INSTRUCTIONS_AVAILABLE    37 PF_SSE4_1_INSTRUCTIONS_AVAILABLE
    40 PF_AVX2_INSTRUCTIONS_AVAILABLE   38 PF_SSE4_2_INSTRUCTIONS_AVAILABLE
    41 PF_AVX512F_INSTRUCTIONS_AVAILABLE
"""

import argparse
import ctypes
import json
import os
import platform
import struct
import subprocess
import sys

IS_WINDOWS = os.name == "nt"

# --- winnt.h PROCESSOR_FEATURE_* -------------------------------------------
PF_NAMES = {
    0: "PF_FLOATING_POINT_PRECISION_ERRATA",
    1: "PF_FLOATING_POINT_EMULATED",
    2: "PF_COMPARE_EXCHANGE_DOUBLE",
    3: "PF_MMX_INSTRUCTIONS_AVAILABLE",
    6: "PF_XMMI_INSTRUCTIONS_AVAILABLE",
    7: "PF_3DNOW_INSTRUCTIONS_AVAILABLE",
    8: "PF_RDTSC_INSTRUCTION_AVAILABLE",
    9: "PF_PAE_ENABLED",
    10: "PF_XMMI64_INSTRUCTIONS_AVAILABLE",
    11: "PF_SSE_DAZ_MODE_AVAILABLE",
    12: "PF_NX_ENABLED",
    13: "PF_SSE3_INSTRUCTIONS_AVAILABLE",
    14: "PF_COMPARE_EXCHANGE128",
    15: "PF_COMPARE64_EXCHANGE128",
    16: "PF_CHANNELS_ENABLED",
    17: "PF_XSAVE_ENABLED",
    20: "PF_SECOND_LEVEL_ADDRESS_TRANSLATION",
    21: "PF_VIRT_FIRMWARE_ENABLED",
    22: "PF_RDWRFSGSBASE_AVAILABLE",
    23: "PF_FASTFAIL_AVAILABLE",
    28: "PF_RDRAND_INSTRUCTION_AVAILABLE",
    32: "PF_RDTSCP_INSTRUCTION_AVAILABLE",
    33: "PF_RDPID_INSTRUCTION_AVAILABLE",
    35: "PF_MONITORX_INSTRUCTION_AVAILABLE",
    36: "PF_SSSE3_INSTRUCTIONS_AVAILABLE",
    37: "PF_SSE4_1_INSTRUCTIONS_AVAILABLE",
    38: "PF_SSE4_2_INSTRUCTIONS_AVAILABLE",
    39: "PF_AVX_INSTRUCTIONS_AVAILABLE",
    40: "PF_AVX2_INSTRUCTIONS_AVAILABLE",
    41: "PF_AVX512F_INSTRUCTIONS_AVAILABLE",
    42: "PF_ERMS_AVAILABLE",
}

# The ones that decide SCENE's popup, plus the state they depend on.
KEY_PF = [17, 36, 37, 38, 39, 40, 41]

KUSER_SHARED_DATA = 0x7FFE0000
KUSD_PROCESSOR_FEATURES_OFFSET = 0x274  # BOOLEAN ProcessorFeatures[64]
KUSD_NT_BUILD_NUMBER_OFFSET = 0x260
KUSD_NATIVE_ARCH_OFFSET = 0x26A

NTSTATUS = {
    0xC0000005: "EXCEPTION_ACCESS_VIOLATION",
    0xC000001D: "EXCEPTION_ILLEGAL_INSTRUCTION",
    0xC0000096: "EXCEPTION_PRIV_INSTRUCTION",
    0xC00000FD: "STACK_OVERFLOW",
    0xC0000409: "FAST_FAIL / security check failure",
    0x80000003: "BREAKPOINT",
    0xC0000602: "FAIL_FAST_EXCEPTION",
}


def _kernel32():
    return ctypes.WinDLL("kernel32", use_last_error=True)


def os_feature_table():
    """IsProcessorFeaturePresent() for every index 0..63 (read-only)."""
    k = _kernel32()
    fn = k.IsProcessorFeaturePresent
    fn.argtypes = [ctypes.c_uint32]
    fn.restype = ctypes.c_int
    out = {}
    for i in range(64):
        try:
            out[i] = bool(fn(i))
        except Exception as exc:  # pragma: no cover - defensive
            out[i] = "error: %s" % exc
    return out


def shared_user_data():
    """Read the kernel's cached feature bytes straight from KUSER_SHARED_DATA."""
    res = {
        "address": hex(KUSER_SHARED_DATA),
        "processor_features_offset": hex(KUSD_PROCESSOR_FEATURES_OFFSET),
        "available": False,
    }
    try:
        raw = ctypes.string_at(
            KUSER_SHARED_DATA + KUSD_PROCESSOR_FEATURES_OFFSET, 64
        )
        res["available"] = True
        res["processor_features_bytes"] = list(raw)
        res["processor_features_hex"] = raw.hex()
        build = ctypes.string_at(
            KUSER_SHARED_DATA + KUSD_NT_BUILD_NUMBER_OFFSET, 4
        )
        res["nt_build_number"] = struct.unpack("<I", build)[0] & 0xFFFF
        arch = ctypes.string_at(KUSER_SHARED_DATA + KUSD_NATIVE_ARCH_OFFSET, 2)
        res["native_processor_architecture"] = struct.unpack("<H", arch)[0]
    except Exception as exc:
        res["error"] = str(exc)
    return res


def os_version():
    """RtlGetVersion - GetVersionEx lies without an app manifest."""
    info = {"platform": platform.platform(), "machine": platform.machine()}
    try:
        class OSVERSIONINFOEXW(ctypes.Structure):
            _fields_ = [
                ("dwOSVersionInfoSize", ctypes.c_uint32),
                ("dwMajorVersion", ctypes.c_uint32),
                ("dwMinorVersion", ctypes.c_uint32),
                ("dwBuildNumber", ctypes.c_uint32),
                ("dwPlatformId", ctypes.c_uint32),
                ("szCSDVersion", ctypes.c_wchar * 128),
                ("wServicePackMajor", ctypes.c_uint16),
                ("wServicePackMinor", ctypes.c_uint16),
                ("wSuiteMask", ctypes.c_uint16),
                ("wProductType", ctypes.c_uint8),
                ("wReserved", ctypes.c_uint8),
            ]

        v = OSVERSIONINFOEXW()
        v.dwOSVersionInfoSize = ctypes.sizeof(v)
        rc = ctypes.WinDLL("ntdll").RtlGetVersion(ctypes.byref(v))
        if rc == 0:
            info.update(
                major=v.dwMajorVersion,
                minor=v.dwMinorVersion,
                build=v.dwBuildNumber,
                product_type=v.wProductType,  # 1=workstation 2=DC 3=server
                suite_mask=v.wSuiteMask,
                csd=v.szCSDVersion,
            )
    except Exception as exc:
        info["error"] = str(exc)
    info["python_bits"] = struct.calcsize("P") * 8
    info["python"] = sys.version.split()[0]
    info["processor_identifier_env"] = os.environ.get("PROCESSOR_IDENTIFIER")
    info["number_of_processors_env"] = os.environ.get("NUMBER_OF_PROCESSORS")
    return info


def cpu_registry():
    """CPU brand string as the kernel recorded it (read-only)."""
    out = {}
    try:
        import winreg

        key = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0",
            0,
            winreg.KEY_READ,
        )
        for name in (
            "ProcessorNameString",
            "Identifier",
            "VendorIdentifier",
            "~MHz",
            "FeatureSet",
            "Platform Specific Field 1",
        ):
            try:
                out[name] = winreg.QueryValueEx(key, name)[0]
            except FileNotFoundError:
                pass
        winreg.CloseKey(key)
    except Exception as exc:
        out["error"] = str(exc)
    return out


def virtualization_hints():
    """Read-only registry reads that explain a zeroed modern feature block.

    Hyper-V / VBS filter CPUID for the root partition; when the kernel's
    extended feature detection sees a filtered leaf 1/7, indices 36..42 of
    KUSER_SHARED_DATA.ProcessorFeatures stay zero even on capable silicon.
    Nothing here is written or started.
    """
    out = {}
    try:
        import winreg

        reads = [
            ("hypervisor_launch_type",
             r"SYSTEM\CurrentControlSet\Services\hvhost", "Start"),
            ("vmms_start",
             r"SYSTEM\CurrentControlSet\Services\vmms", "Start"),
            ("vbs_enable",
             r"SYSTEM\CurrentControlSet\Control\DeviceGuard",
             "EnableVirtualizationBasedSecurity"),
            ("hvci_enabled",
             r"SYSTEM\CurrentControlSet\Control\DeviceGuard\Scenarios"
             r"\HypervisorEnforcedCodeIntegrity", "Enabled"),
            ("credential_guard_running",
             r"SYSTEM\CurrentControlSet\Control\Lsa", "LsaCfgFlags"),
        ]
        for label, subkey, value in reads:
            try:
                key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, subkey, 0,
                                     winreg.KEY_READ)
                try:
                    out[label] = winreg.QueryValueEx(key, value)[0]
                finally:
                    winreg.CloseKey(key)
            except FileNotFoundError:
                out[label] = None      # absent = not configured
            except PermissionError:
                out[label] = "access_denied"
            except Exception as exc:
                out[label] = "error: %s" % exc
    except Exception as exc:
        out["error"] = str(exc)
    out["_note"] = ("hvhost Start: 0=boot 1=system 2=auto 3=demand 4=disabled; "
                    "None = key/value absent")
    return out


# ---------------------------------------------------------------------------
# Opt-in execution test (child process only)
# ---------------------------------------------------------------------------

# cpuid(buf*, leaf, subleaf) -> stores eax,ebx,ecx,edx; returns 0
#   53 56 48 89 ce 89 d0 44 89 c1 0f a2 89 06 89 5e 04 89 4e 08 89 56 0c 31 c0 5e 5b c3
STUB_CPUID = bytes.fromhex(
    "53564889ce89d04489c10fa28906895e04894e0889560c31c05e5bc3"
)
# xgetbv(0) -> eax = XCR0 low dword   (31 c9 0f 01 d0 c3)
STUB_XGETBV = bytes.fromhex("31c90f01d0c3")
# vpxor ymm0,ymm0,ymm0 ; vpermd ymm0,ymm0,ymm0 (AVX2) ; vzeroupper ; xor eax,eax ; ret
STUB_AVX2 = bytes.fromhex("c5fdefc0c4e27d36c0c5f87731c0c3")


def _emit(obj):
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()


class _StubFault(Exception):
    """A stub raised a CPU exception; ctypes turned it into OSError."""

    def __init__(self, step, code):
        super().__init__("%s -> %s" % (step, hex(code)))
        self.step = step
        self.code = code


def _child():
    """Runs in an isolated short-lived process. Emits one JSON line per step."""
    if struct.calcsize("P") * 8 != 64:
        _emit({"step": "unsupported", "reason": "exec-test needs 64-bit Python"})
        return 0

    k = _kernel32()
    k.VirtualAlloc.argtypes = [
        ctypes.c_void_p,
        ctypes.c_size_t,
        ctypes.c_uint32,
        ctypes.c_uint32,
    ]
    k.VirtualAlloc.restype = ctypes.c_void_p
    k.VirtualFree.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_uint32]

    MEM_COMMIT, MEM_RESERVE, PAGE_EXECUTE_READWRITE = 0x1000, 0x2000, 0x40
    MEM_RELEASE = 0x8000

    _emit({"step": "child_start", "pid": os.getpid()})

    addr = k.VirtualAlloc(
        None, 4096, MEM_COMMIT | MEM_RESERVE, PAGE_EXECUTE_READWRITE
    )
    if not addr:
        _emit({"step": "virtualalloc_failed", "gle": ctypes.get_last_error()})
        return 3

    try:
        def run(name, code, proto, *args):
            ctypes.memmove(addr, code, len(code))
            fn = proto(addr)
            _emit({"step": name + ":before"})
            try:
                val = fn(*args)
            except OSError as exc:
                code32 = (exc.winerror or 0) & 0xFFFFFFFF
                _emit(
                    {
                        "step": name,
                        "ok": False,
                        "exception_code": hex(code32),
                        "meaning": NTSTATUS.get(code32, "unknown exception"),
                    }
                )
                raise _StubFault(name, code32)
            _emit({"step": name, "ok": True, "result": val})
            return val

        U32 = ctypes.c_uint32
        cpuid_proto = ctypes.CFUNCTYPE(U32, ctypes.c_void_p, U32, U32)
        buf = ctypes.create_string_buffer(16)

        run("cpuid_leaf0", STUB_CPUID, cpuid_proto, buf, 0, 0)
        regs = struct.unpack("<4I", buf.raw)
        vendor = struct.pack("<3I", regs[1], regs[3], regs[2]).decode(
            "ascii", "replace"
        )
        _emit({"step": "cpuid0", "max_leaf": regs[0], "vendor": vendor})

        run("cpuid_leaf1", STUB_CPUID, cpuid_proto, buf, 1, 0)
        a, b, c, d = struct.unpack("<4I", buf.raw)
        _emit(
            {
                "step": "cpuid1",
                "eax": hex(a),
                "ecx": hex(c),
                "edx": hex(d),
                "hw_xsave": bool(c >> 26 & 1),
                "hw_osxsave": bool(c >> 27 & 1),
                "hw_avx": bool(c >> 28 & 1),
                "hw_fma": bool(c >> 12 & 1),
                "hypervisor_present": bool(c >> 31 & 1),
            }
        )

        run("cpuid_leaf7", STUB_CPUID, cpuid_proto, buf, 7, 0)
        a7, b7, c7, d7 = struct.unpack("<4I", buf.raw)
        _emit(
            {
                "step": "cpuid7",
                "ebx": hex(b7),
                "ecx": hex(c7),
                "hw_avx2": bool(b7 >> 5 & 1),
                "hw_bmi1": bool(b7 >> 3 & 1),
                "hw_bmi2": bool(b7 >> 8 & 1),
                "hw_avx512f": bool(b7 >> 16 & 1),
            }
        )

        xcr0 = run("xgetbv", STUB_XGETBV, ctypes.CFUNCTYPE(U32))
        _emit(
            {
                "step": "xcr0",
                "value": hex(xcr0),
                "x87": bool(xcr0 & 1),
                "sse": bool(xcr0 >> 1 & 1),
                "ymm": bool(xcr0 >> 2 & 1),
                "avx512_opmask": bool(xcr0 >> 5 & 1),
                "avx512_zmm_hi256": bool(xcr0 >> 6 & 1),
                "avx512_hi16_zmm": bool(xcr0 >> 7 & 1),
                "avx_usable_per_os": (xcr0 & 0x6) == 0x6,
            }
        )

        run("avx2_execute", STUB_AVX2, ctypes.CFUNCTYPE(U32))
        _emit({"step": "avx2_execute_verified", "ok": True})
        _emit({"step": "child_done", "ok": True})
        return 0
    except _StubFault as fault:
        _emit(
            {
                "step": "child_done",
                "ok": False,
                "failed_step": fault.step,
                "exception_code": hex(fault.code),
                "meaning": NTSTATUS.get(fault.code, "unknown exception"),
            }
        )
        return 0
    finally:
        k.VirtualFree(addr, 0, MEM_RELEASE)


def exec_test(timeout=30):
    """Parent side: run the child, survive its death, interpret the exit code."""
    if not IS_WINDOWS:
        return {"available": False, "reason": "Windows only"}
    if struct.calcsize("P") * 8 != 64:
        return {"available": False, "reason": "needs 64-bit Python on x64 Windows"}

    cmd = [sys.executable, os.path.abspath(__file__), "--_child"]
    res = {"available": True, "command": cmd, "steps": []}
    try:
        p = subprocess.run(
            cmd, capture_output=True, timeout=timeout, text=True, errors="replace"
        )
    except subprocess.TimeoutExpired:
        res["timeout"] = True
        return res
    except Exception as exc:
        res["error"] = str(exc)
        return res

    for line in (p.stdout or "").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            res["steps"].append(json.loads(line))
        except ValueError:
            res.setdefault("unparsed", []).append(line)

    rc = p.returncode
    res["child_exit_code"] = rc
    res["child_exit_code_hex"] = hex(rc & 0xFFFFFFFF)
    res["child_crashed"] = rc != 0
    if rc != 0:
        res["child_exit_meaning"] = NTSTATUS.get(
            rc & 0xFFFFFFFF, "unknown exit / exception code"
        )
    if p.stderr:
        res["child_stderr_tail"] = p.stderr[-2000:]
    res["avx2_executed_ok"] = any(
        s.get("step") == "avx2_execute_verified" for s in res["steps"]
    )
    for s in res["steps"]:
        if s.get("step") == "child_done" and not s.get("ok"):
            res["fault"] = {
                "failed_step": s.get("failed_step"),
                "exception_code": s.get("exception_code"),
                "meaning": s.get("meaning"),
            }
    return res


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

def verdict(pf, kusd, ex, vh=None):
    """Plain-language reading of the evidence. Nothing here is a guess about
    hardware; each line names the observation it comes from."""
    lines = []
    avx2_os = pf.get(40)
    xsave_os = pf.get(17)
    lines.append(
        "OS says PF_AVX2_INSTRUCTIONS_AVAILABLE(40) = %s  <- this single value "
        "decides SCENE's popup." % avx2_os
    )
    lines.append(
        "OS says PF_XSAVE_ENABLED(17) = %s, PF_AVX(39) = %s, "
        "PF_SSSE3(36) = %s, PF_SSE4_1(37) = %s, PF_SSE4_2(38) = %s, "
        "PF_AVX512F(41) = %s"
        % (xsave_os, pf.get(39), pf.get(36), pf.get(37), pf.get(38), pf.get(41))
    )
    lines.append(
        "NOTE: 36 is PF_SSSE3, not PF_XSAVE_ENABLED (which is 17). "
        "Earlier notes that labelled 36 as XSAVE were mis-numbered."
    )

    if kusd.get("available"):
        b = kusd["processor_features_bytes"]
        zero = [i for i in range(64) if b[i] == 0]
        lines.append(
            "KUSER_SHARED_DATA feature bytes agree with the API: %s"
            % all(bool(b[i]) == bool(pf.get(i)) for i in range(64)
                  if isinstance(pf.get(i), bool))
        )
        lines.append("Zero-valued feature indices: %s" % zero)
        ext = [i for i in (36, 37, 38, 39, 40, 41, 42) if b[i] == 0]
        if ext and len(ext) == 7:
            lines.append(
                "The whole modern block 36..42 (SSSE3/SSE4.1/SSE4.2/AVX/AVX2/"
                "AVX512F/ERMS) is zero while older bits are set. SSSE3/SSE4 do "
                "not need XSAVE, so this is the kernel's extended feature "
                "detection not running - not missing silicon and not an AVX "
                "state problem. Check the virtualization hints below."
            )
        elif ext:
            lines.append("Zero within 36..42: %s" % ext)
        if b[20] or b[21]:
            lines.append(
                "PF_SECOND_LEVEL_ADDRESS_TRANSLATION(20)=%s, "
                "PF_VIRT_FIRMWARE_ENABLED(21)=%s. These are capability/firmware "
                "indications and do NOT by themselves prove a hypervisor is "
                "running; use CPUID leaf 1 ECX bit 31 (--exec-test) for that."
                % (bool(b[20]), bool(b[21]))
            )
        if vh:
            absent = [k for k in ("vmms_start", "vbs_enable", "hvci_enabled",
                                  "credential_guard_running")
                      if vh.get(k) is None]
            if len(absent) == 4:
                lines.append(
                    "No Hyper-V role (vmms absent) and no VBS/HVCI/Credential "
                    "Guard configured. That removes hypervisor CPUID "
                    "filtering as an explanation for the zeroed block, and "
                    "points at the OS build itself not reporting PF >= 36. "
                    "Confirm by running this probe on a second host of the "
                    "same build and on a newer build."
                )
            else:
                lines.append(
                    "Virtualization configured: %s"
                    % {k: vh.get(k) for k in
                       ("hypervisor_launch_type", "vmms_start", "vbs_enable",
                        "hvci_enabled", "credential_guard_running")}
                )

    if ex and ex.get("available"):
        steps = {s.get("step"): s for s in ex.get("steps", [])}
        c1 = steps.get("cpuid1", {})
        c7 = steps.get("cpuid7", {})
        x = steps.get("xcr0", {})
        if c1 or c7:
            lines.append(
                "CPUID: hw_xsave=%s hw_osxsave=%s hw_avx=%s hw_avx2=%s "
                "hw_avx512f=%s hypervisor=%s"
                % (c1.get("hw_xsave"), c1.get("hw_osxsave"), c1.get("hw_avx"),
                   c7.get("hw_avx2"), c7.get("hw_avx512f"),
                   c1.get("hypervisor_present"))
            )
        if x:
            lines.append(
                "XGETBV XCR0=%s (x87=%s sse=%s ymm=%s) -> OS-managed AVX state: %s"
                % (x.get("value"), x.get("x87"), x.get("sse"), x.get("ymm"),
                   x.get("avx_usable_per_os"))
            )
        if ex.get("avx2_executed_ok"):
            if avx2_os is False:
                lines.append(
                    "RESULT: an actual AVX2 instruction (vpermd ymm) EXECUTED "
                    "SUCCESSFULLY in the child process while the OS flag says "
                    "False. The silicon and the OS context-switch state are "
                    "fine; only the cached feature flag is wrong. Bypassing "
                    "SCENE's gate is safe on this machine."
                )
            else:
                lines.append(
                    "RESULT: an actual AVX2 instruction (vpermd ymm) EXECUTED "
                    "SUCCESSFULLY and the OS flag agrees (True). This machine "
                    "is consistent and would NOT show SCENE's AVX2 popup - "
                    "use it as the known-good reference, and run the same "
                    "probe on the failing host."
                )
        elif ex.get("fault"):
            f = ex["fault"]
            lines.append(
                "RESULT: step '%s' raised %s (%s). That instruction is NOT "
                "safely executable here - bypassing SCENE's gate would move "
                "the failure to a crash inside SCENE. Fix the OS/hypervisor "
                "XSAVE state (or the VM CPU model) first."
                % (f.get("failed_step"), f.get("exception_code"),
                   f.get("meaning"))
            )
        elif ex.get("child_crashed"):
            lines.append(
                "RESULT: the child died with %s (%s). AVX2 is NOT safely "
                "executable here - bypassing the gate would move the failure "
                "to a crash inside SCENE. Fix the OS/hypervisor XSAVE state "
                "first."
                % (ex.get("child_exit_code_hex"), ex.get("child_exit_meaning"))
            )
        else:
            lines.append(
                "RESULT: execution test incomplete - see steps/exit code."
            )
    else:
        lines.append(
            "Re-run with --exec-test to compare CPUID/XGETBV against the OS "
            "flag and to prove whether AVX2 really executes (isolated child "
            "process; this parent survives a crash)."
        )
    return lines


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Read-only AVX2 / OS processor-feature probe (FARO SCENE gate)."
    )
    ap.add_argument("--exec-test", action="store_true",
                    help="opt-in: run CPUID/XGETBV/AVX2 in an isolated child process")
    ap.add_argument("--json", action="store_true", help="print JSON only")
    ap.add_argument("--report", metavar="PATH", help="also write the JSON report here")
    ap.add_argument("--timeout", type=int, default=30, help="child timeout seconds")
    ap.add_argument("--_child", action="store_true", help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    if args._child:
        return _child()

    if not IS_WINDOWS:
        print("This probe is Windows-only.", file=sys.stderr)
        return 2

    pf = os_feature_table()
    kusd = shared_user_data()
    report = {
        "probe": "probe_avx2_windows.py",
        "version": 1,
        "mode": "read-only+exec-test" if args.exec_test else "read-only",
        "host": platform.node(),
        "os": os_version(),
        "cpu_registry": cpu_registry(),
        "virtualization_hints": virtualization_hints(),
        "is_processor_feature_present": {str(i): pf[i] for i in range(64)},
        "key_features": {
            "%d:%s" % (i, PF_NAMES.get(i, "PF_%d" % i)): pf[i] for i in KEY_PF
        },
        "kuser_shared_data": kusd,
        "exec_test": exec_test(args.timeout) if args.exec_test else None,
    }
    report["verdict"] = verdict(pf, kusd, report["exec_test"],
                                report["virtualization_hints"])

    if args.json:
        print(json.dumps(report, indent=1))
    else:
        print("=" * 72)
        print("AVX2 / OS processor-feature probe  (mode: %s)" % report["mode"])
        print("=" * 72)
        o = report["os"]
        print("Host          : %s" % report["host"])
        print("OS            : %s.%s build %s (ProductType=%s)"
              % (o.get("major"), o.get("minor"), o.get("build"),
                 o.get("product_type")))
        print("Python        : %s (%d-bit)" % (o.get("python"), o.get("python_bits")))
        print("CPU (registry): %s"
              % report["cpu_registry"].get("ProcessorNameString"))
        print("PROCESSOR_IDENTIFIER: %s" % o.get("processor_identifier_env"))
        vh = report["virtualization_hints"]
        print("Virtualization hints (read-only registry):")
        for k in ("hypervisor_launch_type", "vmms_start", "vbs_enable",
                  "hvci_enabled", "credential_guard_running"):
            print("  %-24s %s" % (k, vh.get(k)))
        print("-" * 72)
        print("IsProcessorFeaturePresent - key indices:")
        for i in KEY_PF:
            print("  %2d  %-38s %s" % (i, PF_NAMES.get(i, "?"), pf[i]))
        print("-" * 72)
        if kusd.get("available"):
            print("KUSER_SHARED_DATA ProcessorFeatures[64] @ 0x%X:"
                  % (KUSER_SHARED_DATA + KUSD_PROCESSOR_FEATURES_OFFSET))
            b = kusd["processor_features_bytes"]
            for row in range(0, 64, 16):
                print("  [%2d..%2d] %s" % (
                    row, row + 15, " ".join("%d" % v for v in b[row:row + 16])))
        else:
            print("KUSER_SHARED_DATA read failed: %s" % kusd.get("error"))
        print("-" * 72)
        for line in report["verdict"]:
            print("* " + line)
        print("=" * 72)

    if args.report:
        with open(args.report, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=1)
        print("Report written: %s" % args.report)
    return 0


if __name__ == "__main__":
    sys.exit(main())