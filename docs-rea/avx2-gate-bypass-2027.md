# AVX2 startup gate — FARO SCENE 2027.0.1.17980 on Windows Server 2019

- Targets:
  - `C:\Program Files\FARO\SCENE\2027.0.1.17980\SCENE.exe` — 6,115,200 B.
    Vendor baseline SHA-256
    `e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf`;
    licence-patched SHA-256 (current installed state on the analysis host)
    `6e0764fe4903570cc1ef84b79c5bd5331c8b04f6c5da86a9bbe2660d3eab1ece`.
  - `C:\Program Files\FARO\SCENE\2027.0.1.17980\iQLib.dll` — 27,059,072 B,
    SHA-256
    `5b42c667d0690658028ef30dcf152862c76173d3229ff87a9a497c350a427526`
    (reviewed only; **not patched**).
- Date: 2026-12-26.
- Status: **gate located and understood; probe built and self-tested; 1-byte
  patcher built and copy-tested. NEWSRV01 `--exec-test` PASSED (§4.5), so the
  patch is cleared for that host. Still NOT applied to any installed tree.**
- Method / tools: read-only Zword 0.2.3 (`find-string`, `find-function`,
  `xrefs`, `instructions-at`, `decompile`) against the installed 2027 tree;
  pure-stdlib Python PE parsing (section table, export table, byte reads);
  a new pure-stdlib Windows probe (`tools/probe_avx2_windows.py`) run on the
  analysis host and, by the user, on `NEWSRV01`; a new pure-stdlib patcher
  (`tools/patch_scene_2027_avx2.py`) exercised on copies only. No FARO binary
  was executed, no network access, no install-directory write.
- Evidence location: `evidence/raw/zword-scene-2027-avx-*.json`,
  `evidence/raw/zword-iqlib-2027-*`,
  `evidence/raw/zword-scene-2027-decompile-0x14002f230.txt`,
  `evidence/raw/avx2-patch-2027-test-*.json`,
  `evidence/raw/avx2-probe-kaps-i7-selftest.json`,
  `evidence/runtime/avx2-gate-2027/` (popup screenshot + two `NEWSRV01` probe
  runs), `extracted/avx2-patch-2027/` (gitignored copy-test artifacts).
- Confidence: **observed** (bytes, addresses, PE offsets, export RVAs, string
  literals, decompiled call structure, probe readings); **derived** (hashes,
  RVA→offset mapping, branch target arithmetic); **inferred** (why the OS
  reports the flags it does, and what happens after the gate is removed).

## 1. Symptom

`NEWSRV01` — Windows Server 2019, `10.0.17763`, `ProductType=3`, Intel Xeon
Gold 6140 (Skylake-SP, Family 6 Model 85 Stepping 4). SCENE shows a modal
error at launch and exits:

> **SCENE**
> The processor of this computer does not support the AVX2 instruction set,
> which SCENE requires.
>
> Please use a computer with an Intel Core processor of the 4th generation
> (2013) or newer, or an AMD Ryzen processor. In a virtual machine, set the
> virtual processor to the host processor type so that it provides AVX2.

Screenshot (user-supplied, 14,504 B, SHA-256
`aacdc6ca049aef706537f5a413b9afb36a6080ec6c9633748e232839852c0d48`):
`evidence/runtime/avx2-gate-2027/newsrv01-avx2-popup.png`.

The user reports this as a general SCENE-on-Server-2019 incompatibility, not a
one-off machine fault. §3 explains why that framing is probably correct.

## 2. The gate (observed)

### 2.1 The string and its single user

`SCENE.exe` `.rdata`, file offset `0x275B70`, RVA `0x276770`,
VA `0x140276770`, UTF-16LE, 628 B: the exact dialog text above (the second
paragraph continues at file `0x275C32` / VA `0x140276832`).

Zword `find-string` reports **one** reference, at `0x14001A87B`, inside
`sub_140019EF0` (`CAppApp::InitInstance`, source
`…\ScanSoftware\FAROScene\App\App.cpp`) —
`evidence/raw/zword-scene-2027-avx-findstring.json`.

### 2.2 The branch

`instructions-at 0x14001A820` (`evidence/raw/zword-scene-2027-avx-instructions-gate.json`):

| VA | Bytes | Meaning |
|---|---|---|
| `0x14001A82E` | `ff 15 ec 55 25 00` | `call [rip+0x2555EC]` → IAT `0x14026FE20` = `iQLib!HardwareCheck::startCollecting` |
| `0x14001A834` | `ff 15 ee 55 25 00` | `call [rip+0x2555EE]` → IAT `0x14026FE28` = `iQLib!HardwareCheck::isAvx2Supported` |
| `0x14001A83A` | `84 c0` | `test al, al` |
| `0x14001A83C` | `75 65` | `jnz 0x14001A8A3` — the "AVX2 present" path |
| `0x14001A83E` | `49 8b 45 00 …` | fallthrough: build app-name string, `MessageBoxW(0, 0x140276770, name, 0x10)`, `InitInstance` returns 0 |

`0x10` is `MB_ICONERROR` — matches the red-X icon in the screenshot. The
branch target `0x14001A8A3` starts `48 8b 0d 36 51 25 00` (`mov rcx,[rip+…]`
→ `0x14026F9E0`) then calls `iQ::Version::getAppVersion`, i.e. the normal
continuation of `InitInstance` (decompiled in
`evidence/raw/zword-scene-2027-decompile-0x140019ef0.txt`, line 247:
`if ((uint8_t)iQ::HardwareCheck::isAvx2Supported() != 0) { … }`).

Zword `xrefs` on the import slot `0x14026FE28` returns **exactly one**
reference, `0x14001A834` (`evidence/raw/zword-scene-2027-avx-xrefs.json`).
The import is `?isAvx2Supported@HardwareCheck@iQ@@YA_NXZ` from `iQLib.dll`
(`evidence/raw/zword-scene-2027-avx-findfunction.json`).

### 2.3 What `isAvx2Supported` actually does

`iQLib.dll` export ordinal 21003, RVA `0x412E80`, VA `0x180412E80`, file
offset `0x412280` (export table parsed directly; Zword's export-table reader
fails on this DLL with "invalid or overlong PE string", so the RVA came from
a stdlib parse). Decompiled
(`evidence/raw/zword-iqlib-2027-isAvx2Supported.txt`):

```c
uint64_t sub_180412e80() {
  uint64_t v1 = IsProcessorFeaturePresent(0x28);   // 40
  return (v1 & 0xffffffffffffff00) | ((uint32_t)v1 != 0);
}
```

**Observed:** the whole hardware decision is
`IsProcessorFeaturePresent(PF_AVX2_INSTRUCTIONS_AVAILABLE /*40*/)`. No CPUID,
no XGETBV, no brand-string or VM heuristic. The user's hypothesis is confirmed
at the instruction level.

### 2.4 No second AVX2 gate

- `SCENE.exe` imports `IsProcessorFeaturePresent` directly, with two call
  sites (`0x14024A600`, `0x14024C962`). Both load `ecx = 0x17` (23,
  `PF_FASTFAIL_AVAILABLE`) — CRT/security helpers, unrelated to AVX2.
- `iQLib.dll`'s own string *"The CPU (or virtual machine) does not support
  AVX2, SCENE crashes with an illegal instruction"* (VA `0x181136C30`) has one
  user: `0x180414D3E` inside `?toDescription@HardwareCheck@iQ@@…`
  (`0x180414CB0`) — it is the **description text of a `Risk` enum value**, not
  a gate (`evidence/raw/zword-iqlib-2027-avx-findstring.json`).
- `sub_14002F230` (`logHardwareInformation`, `App.cpp`) calls
  `getHardwareInfo` + `check` + `describe` + `toDescription` and writes
  `"Hardware information:"` / `"Risky hardware: "` log lines plus a `ZLog`
  message with `cpuFamily`/`cpuModel`. It shows **no dialog** and returns no
  abort (`evidence/raw/zword-scene-2027-decompile-0x14002f230.txt`).

**Derived:** removing the single branch at `0x14001A83C` removes the only
startup abort caused by the AVX2 feature flag. The vendor's own risk text is
the warning that AVX2 kernels may then fault (§5.3).

## 3. What NEWSRV01's OS actually reports

User-run read-only probe output, two runs (verbatim:
`evidence/runtime/avx2-gate-2027/newsrv01-probe-readonly.txt`, 2,987 B, SHA-256
`92cfcec2dc74a562afadf77bf9839d444ff4b959e43d1b39fcc157b0ecc3cdaf`; and
`…-newsrv01-probe-readonly-v2.txt`, 3,891 B, SHA-256
`5ba01fe2e2f8ef82a593389a1055a6d72db735ad711a4251247f1e6a74572511`,
with the virtualization hints):

| PF index | Name | NEWSRV01 (17763) | Kaps_i7 (26300, reference) |
|---|---|---|---|
| 17 | `PF_XSAVE_ENABLED` | **True** | True |
| 20 | `PF_SECOND_LEVEL_ADDRESS_TRANSLATION` | True | False |
| 21 | `PF_VIRT_FIRMWARE_ENABLED` | True | True |
| 32 | `PF_RDTSCP_INSTRUCTION_AVAILABLE` | True | True |
| 36 | `PF_SSSE3_INSTRUCTIONS_AVAILABLE` | **False** | True |
| 37 | `PF_SSE4_1_INSTRUCTIONS_AVAILABLE` | **False** | True |
| 38 | `PF_SSE4_2_INSTRUCTIONS_AVAILABLE` | **False** | True |
| 39 | `PF_AVX_INSTRUCTIONS_AVAILABLE` | **False** | True |
| 40 | `PF_AVX2_INSTRUCTIONS_AVAILABLE` | **False** | True |
| 41 | `PF_AVX512F_INSTRUCTIONS_AVAILABLE` | **False** | False (CPU lacks it) |
| 42 | `PF_ERMS_AVAILABLE` | **False** | True |

The raw `KUSER_SHARED_DATA.ProcessorFeatures[64]` byte array at `0x7FFE0274`
agrees with the API on every index, so this is the kernel's cached table, not
a user-mode hook.

### 3.1 Two corrections to the earlier diagnosis

1. **`PF_XSAVE_ENABLED` is 17, not 36.** `36` is
   `PF_SSSE3_INSTRUCTIONS_AVAILABLE` (`winnt.h`). The earlier note that
   "36 = XSAVE is False" was mis-numbered; XSAVE is in fact **enabled** on
   NEWSRV01.
2. **This is not an AVX/XSAVE state problem.** SSSE3, SSE4.1, SSE4.2 and ERMS
   need no XSAVE state at all, yet they are also `False`. Every index **≥ 36**
   is zero while indices ≤ 35 are populated as the CPU allows (33 `RDPID` and
   35 `MONITORX` are legitimately absent on Skylake-SP). The kernel simply
   never filled the modern feature block.

### 3.2 Virtualization state on NEWSRV01 (observed, second probe run)

| Registry read | Value | Reading |
|---|---|---|
| `HKLM\SYSTEM\CurrentControlSet\Services\hvhost\Start` | `3` | demand-start — the inbox default, not boot-launched |
| `…\Services\vmms\Start` | absent | **Hyper-V role not installed** |
| `…\Control\DeviceGuard\EnableVirtualizationBasedSecurity` | absent | VBS not configured |
| `…\DeviceGuard\Scenarios\HypervisorEnforcedCodeIntegrity\Enabled` | absent | HVCI not configured |
| `…\Control\Lsa\LsaCfgFlags` | absent | Credential Guard not configured |

`PF_SECOND_LEVEL_ADDRESS_TRANSLATION(20)` and `PF_VIRT_FIRMWARE_ENABLED(21)`
are both `True`, but those are capability/firmware indications and do **not**
by themselves prove a hypervisor is running. (The first probe revision
asserted "consistent with a hypervisor being active"; that wording was too
strong and was corrected after this run. The authoritative check is CPUID
leaf 1 ECX bit 31, reported by `--exec-test`.)

### 3.3 Leading hypothesis (inferred, testable)

**Server 2019's kernel (17763) does not populate `ProcessorFeatures[36..]` at
all**, so `IsProcessorFeaturePresent(36..42)` returns `FALSE` for *every*
Server 2019 machine regardless of CPU. Supporting observations:

- every index ≥ 36 is zero, including SSSE3/SSE4.1/SSE4.2/ERMS which need no
  XSAVE state and which Skylake-SP definitely implements;
- indices ≤ 35 are populated correctly for this CPU (17 XSAVE true, 32 RDTSCP
  true, 33 RDPID / 35 MONITORX legitimately absent);
- `PF_XSAVE_ENABLED` is **true**, so the "OS won't manage extended state"
  story does not hold;
- **no Hyper-V role and no VBS/HVCI** (§3.2), and CPUID leaf 1 ECX bit 31
  reports **`hypervisor=False`** on NEWSRV01 (§4.5) — hypervisor CPUID
  filtering is **ruled out**, not merely weakened;
- `XCR0 = 0xFF` on NEWSRV01 (§4.5): the OS manages x87/SSE/YMM **and**
  opmask/ZMM state, i.e. extended-state context switching fully works while
  the feature flags read `False`;
- clearing `xsavedisable`, `ems` and Hyper-V BCD flags changed nothing, as
  expected if those were never the cause.

This matches the user's "incompatibility in general on Windows Server 2019"
framing: it would be an OS-build limitation, not a fault of this OS image.

**Still inferred, not confirmed.** The decisive check is to run the same
read-only probe on a second 17763 host and on a newer build (Server 2022 /
Windows 10 1809+). If 36..42 are zero on every 17763 machine and non-zero on
newer builds, the hypothesis is confirmed and the clean fix is a supported OS
rather than a binary patch. What *is* now established by observation is that
AVX2 executes correctly on NEWSRV01 (§4.5), which is what the patch decision
depends on.

## 4. The probe — `tools/probe_avx2_windows.py`

Pure Python 3 stdlib (`ctypes`, `struct`, `winreg`, `subprocess`). No packages,
no network, no FARO file access, no install-tree writes.

### 4.1 Default mode (pure read-only)

- `IsProcessorFeaturePresent(i)` for all `i` in 0..63.
- The 64 raw `KUSER_SHARED_DATA.ProcessorFeatures` bytes at `0x7FFE0274`,
  plus `NtBuildNumber` (`0x260`) and `NativeProcessorArchitecture` (`0x26A`),
  cross-checked against the API.
- True OS build via `ntdll!RtlGetVersion` (not the manifest-limited
  `GetVersionEx`), `ProductType`, Python bitness.
- CPU brand from `HKLM\HARDWARE\DESCRIPTION\System\CentralProcessor\0`.
- Virtualization hints (read-only): `hvhost\Start`, `vmms\Start`,
  `DeviceGuard\EnableVirtualizationBasedSecurity`,
  `…\HypervisorEnforcedCodeIntegrity\Enabled`, `Lsa\LsaCfgFlags`.

### 4.2 `--exec-test` (opt-in, isolated)

Spawns a **short-lived child process** that allocates one private RWX page and
runs three tiny stubs, emitting one flushed JSON line per step:

1. `CPUID` leaves 0, 1, 7 → vendor, `XSAVE`/`OSXSAVE`/`AVX`/`FMA`,
   `AVX2`/`BMI1`/`BMI2`/`AVX512F`, and the **hypervisor-present bit**
   (leaf 1 ECX bit 31).
2. `XGETBV(0)` → `XCR0`, decoded into x87/SSE/YMM/AVX-512 state bits.
3. One real AVX2 instruction: `vpxor ymm0,ymm0,ymm0` (`c5 fd ef c0`),
   `vpermd ymm0,ymm0,ymm0` (`c4 e2 7d 36 c0`), `vzeroupper`, `ret`.

If a stub faults, `ctypes` surfaces it as `OSError` with the NTSTATUS; the
child reports the code and exits cleanly. If it dies hard, the parent survives
and decodes the exit code (`0xC000001D` = illegal instruction, etc.). The
parent never executes machine code itself.

### 4.3 Self-test on the analysis host (observed)

`evidence/raw/avx2-probe-kaps-i7-selftest.json` (6,576 B, SHA-256
`67e90ccb30aac4f6c7eced31d8851d15eee2af3f04ffa60437518c812a468393`):

- Read-only: all key flags `True` except AVX-512F (Zen 3 lacks it); KUSD bytes
  agree with the API on all 64 indices — this validates offset `0x274` and the
  PF numbering used above.
- `--exec-test`: `hw_avx2=True`, `hypervisor=True` (VBS/HVCI on this host),
  `XCR0=0x7`, AVX2 stub executed OK.
- **Negative control:** a copy with the AVX2 stub replaced by `ud2`
  (`extracted/avx2-probe-selftest/probe_ud2.py`) produced
  `step 'avx2_execute' raised 0xc000001d (EXCEPTION_ILLEGAL_INSTRUCTION)` and
  the **parent exited 0**. The failure path is proven, not assumed.

### 4.4 How to run it on NEWSRV01, and the decision rule

```powershell
# read-only (already done once):
python probe_avx2_windows.py --report C:\temp\newsrv01-avx2-readonly.json

# decisive test — run this:
python probe_avx2_windows.py --exec-test --report C:\temp\newsrv01-avx2-exec.json
```

| `--exec-test` outcome | Meaning | Action |
|---|---|---|
| `avx2_execute_verified`, `XCR0` has YMM (`0x6`) | silicon + OS context-switch state are fine; only the cached flag is wrong | patching is safe (§5) |
| `avx2_execute` raises `0xC000001D` | AVX2 genuinely not executable | **do not patch** — fix the OS/hypervisor first |
| `xgetbv` raises `0xC000001D` | `CR4.OSXSAVE` off for user mode | **do not patch** |
| `hw_avx2=False` in CPUID | the CPU/VM really lacks AVX2 | **do not patch**; fix the VM CPU model |

### 4.5 NEWSRV01 `--exec-test` result (observed, user-run 2026-12-26)

`evidence/runtime/avx2-gate-2027/newsrv01-probe-exectest.txt` (3,413 B,
SHA-256 `b477531f519ff6db8f6af4a7881864b5043c4b63a336a93bb5dc1f781ea97f04`):

```
CPUID: hw_xsave=True hw_osxsave=True hw_avx=True hw_avx2=True
       hw_avx512f=True hypervisor=False
XGETBV XCR0=0xff (x87=True sse=True ymm=True) -> OS-managed AVX state: True
RESULT: an actual AVX2 instruction (vpermd ymm) EXECUTED SUCCESSFULLY in the
        child process while the OS flag says False.
```

Readings:

- **`hypervisor=False`** (CPUID.1:ECX[31]) — bare metal. Together with the
  absent `vmms`/VBS/HVCI values this **rules out** hypervisor CPUID filtering.
- **`XCR0 = 0xFF`** — bits 0..7 (x87, SSE, YMM, BNDREG, BNDCSR, opmask,
  ZMM_Hi256, Hi16_ZMM) all enabled. The OS fully manages extended state,
  including AVX-512, while reporting AVX/AVX2/AVX512F as unavailable.
- **`hw_avx512f=True`** and the AVX2 stub executed — the silicon and the
  context-switch path are both fine.

**Decision (§4.4 row 1 satisfied): bypassing SCENE's AVX2 gate on NEWSRV01 is
cleared.** The only thing wrong is the cached `KUSER_SHARED_DATA` block.

This run used the probe revision before the wording fix, so it still prints
"consistent with a hypervisor being active" for PF 20/21; that line is
superseded by `hypervisor=False`.

## 5. The patch (built, copy-tested, cleared for NEWSRV01, not applied)

### 5.1 Site

| Item | Value |
|---|---|
| Function | `sub_140019EF0` (`CAppApp::InitInstance`) |
| Instruction | `jnz 0x14001A8A3` at VA `0x14001A83C` |
| RVA / section | `0x1A83C` / `.text` |
| File offset | `0x19C3C` (105,532) |
| Original bytes | `75 65` |
| Patched bytes | `EB 65` (`jmp 0x14001A8A3`) |
| Change size | **1 byte** (`0x75` → `0xEB`) |

The `call isAvx2Supported` still executes, so `startCollecting`,
`logHardwareInformation` and the `Risk` diagnostics keep their truthful
values; only the abort branch is removed. `iQLib.dll` is untouched.

### 5.2 Why this shape

- One byte, one instruction, no stack/frame/cleanup change, no import edit.
- The displacement `0x65` is preserved, so the branch target is unchanged.
- Alternatives rejected: forcing `al=1` after the call (2 bytes, same effect,
  less transparent); patching `iQLib!isAvx2Supported` to `mov eax,1; ret`
  (6 bytes, but it lies to *every* consumer including the hardware-check
  diagnostics, and touches a 27 MB DLL); NOP-ing the `MessageBoxW` (leaves
  `InitInstance` returning 0, so SCENE still exits).

### 5.3 Side effects and risk

- **The gate exists for a reason.** The vendor's own `Risk` description says
  SCENE "crashes with an illegal instruction" without AVX2. Removing the gate
  converts a clean error dialog into a possible later crash **if AVX2 is not
  actually executable**. This is exactly what §4.4 decides. Whether SCENE's
  kernels use AVX2 unconditionally is **not verified** (see Unknowns).
- Invalidates `SCENE.exe`'s Authenticode signature and stored PE checksum;
  neither is updated. Other hosts' AV/SmartScreen/WDAC policy may react.
- Does not touch licensing, HASP, `iQLib.dll`, telemetry, WebShare or Sphere.

### 5.4 Composition with the licence patch

The two patches are independent and compose (different sites, no overlap):

| Image | SHA-256 |
|---|---|
| vendor original | `e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf` |
| + licence patch (`0xBE660`, 6 B) | `6e0764fe4903570cc1ef84b79c5bd5331c8b04f6c5da86a9bbe2660d3eab1ece` |
| + AVX2 patch only (`0x19C3C`, 1 B) | `ff4ddbd91978040f4c47c06d31e06570108357433e769a2b61b1571804a51e85` |
| + both | `80180f9b49e3d437f3976851938d0f3e1680e2cee24ca7faf4527b9f040b8039` |

Backups use **different suffixes** (`.bak-YYYYMMDD` for the licence patcher,
`.bak-avx2-YYYYMMDD` for this one), so they do not clobber each other. Restore
in reverse order of application: restoring the licence backup after the AVX2
patch would also discard the AVX2 patch.

### 5.5 Patcher — `tools/patch_scene_2027_avx2.py`

`check` / `apply` / `verify` / `restore`, `--file`, `--report`, `--suffix`,
`--backup`. Always JSON; exit 0 ok, 1 verification failure, 2 refused.

Build matching is **signature-based, not hash-pinned**, so it works on both
the vendor image and the licence-patched image (and reports
`known_build: null` for anything else):

1. PE32+ magic `0x20B`, image base `0x140000000`, 7 sections, size 6,115,200.
2. RVA `0x1A83C` resolved through the section table must land in `.text` at
   file offset `0x19C3C`.
3. A 16-byte context must equal
   `ff15ec552500 ff15ee552500 84c0 7565` (or `…eb65` when already patched).
4. Both rip-relative `FF15` displacements must decode to IAT `0x26FE20`
   (`startCollecting`) and `0x26FE28` (`isAvx2Supported`).
5. The branch target `0x1A8A3` must begin `48 8b 0d`.

`apply` refuses while `SCENE.exe` is running, backs up with `shutil.copy2`,
verifies the backup hash, writes **one byte** in place (`r+b` + `flush` +
`os.fsync`, preserving ACLs), then re-reads and asserts the diff is exactly
`[0x19C3C]`. Re-apply is idempotent. `verify` additionally reverts the byte in
memory and requires the result to equal the backup's SHA-256. `restore`
refuses a backup that differs anywhere beyond the patch site.

### 5.6 Copy-test results (observed, 2026-12-26)

On `extracted/avx2-patch-2027/SCENE.exe` (copy of the installed licence-patched
image) — reports `evidence/raw/avx2-patch-2027-test-copy.json` (SHA-256
`adbefccd5089ebaa29bca0e67f42cc7ed741e4aedafee3566bea9fbea6246d14`) and
`…-test-copy-verify.json` (SHA-256
`2b1f275e4ee2c4a74e421ba6395b8199ac0b14177045cf58a9676f47bfd62951`):

1. `check` → `state=original`, site `75 65`, offset `0x19c3c`.
2. `apply` → `patched`, `6e0764fe…` → `80180f9b…`, **changed_byte_count = 1**,
   diff `75`→`eb` at `0x19c3c`; backup hash equals the before hash.
3. `verify` → `PASS`, all six checks true including
   `exactly_one_byte_vs_backup` and `reverted_equals_backup`.
4. `apply` again → `already_patched`, no write.
5. `restore` → `restored`, back to `6e0764fe…`.
6. `check` → `state=original`.

On the **vendor** image copy (`SCENE-vendor.exe`) —
`evidence/raw/avx2-patch-2027-test-vendor.json` (SHA-256
`f89371fdb28510a7581949d534a235a86eef847c3f294fdf78b2f0e4dff9904e`):
`e8ce4543…` → `ff4ddbd9…`, again exactly 1 byte.

Refusal tests: a copy with `test al,al` corrupted to `85 c0` →
`refused_unknown_build` (exit 2), target untouched. A copy with one byte
flipped far from the site (`0x1000`) is accepted but reports
`known_build: null` — by design, since matching is signature-based.

Both test copies are **left in the patched state** so their hashes resolve;
their `.bak-avx2-20261226` backups hold the pre-patch bytes.

## 6. Recommended sequence on NEWSRV01

1. ~~Run `probe_avx2_windows.py --exec-test` (§4.4).~~ **Done 2026-12-26 —
   passed** (§4.5): AVX2 executed, `XCR0=0xFF`, `hypervisor=False`.
2. If it passes, copy `tools/patch_scene_2027_avx2.py` to NEWSRV01 and run
   `check` against its own installed `SCENE.exe` first — confirm
   `state=original`, `file_offset=0x19c3c` and a recognised context.
3. `apply` (creates `SCENE.exe.bak-avx2-<date>`), then `verify` → expect
   `PASS` with a 1-byte diff. Record before/after SHA-256.
4. Launch SCENE. If the licence dialog also appears there, apply the licence
   patcher as well (§5.4 ordering).
5. Rollback: `python patch_scene_2027_avx2.py restore --file "<installed SCENE.exe>"`.

To settle §3.2 instead of bypassing, run the same read-only probe on a second
Server 2019 host and on a Server 2022 / Windows 10 1809+ host. If 36..42 are
zero on every 17763 machine and non-zero on newer builds, the OS-build
hypothesis is confirmed and the clean fix is a supported OS, not a patch.

## Evidence map

| Evidence | Path |
|---|---|
| Popup screenshot (user-supplied) | `evidence/runtime/avx2-gate-2027/newsrv01-avx2-popup.png` |
| NEWSRV01 read-only probe output, run 1 (user-pasted) | `evidence/runtime/avx2-gate-2027/newsrv01-probe-readonly.txt` |
| NEWSRV01 read-only probe output, run 2 + virtualization hints | `evidence/runtime/avx2-gate-2027/newsrv01-probe-readonly-v2.txt` |
| NEWSRV01 `--exec-test` output (AVX2 executed, XCR0=0xFF, no hypervisor) | `evidence/runtime/avx2-gate-2027/newsrv01-probe-exectest.txt` |
| Dialog string → single xref | `evidence/raw/zword-scene-2027-avx-findstring.json` |
| Import slot identity | `evidence/raw/zword-scene-2027-avx-findfunction.json` |
| Single call-site xref | `evidence/raw/zword-scene-2027-avx-xrefs.json` |
| Gate instruction bytes | `evidence/raw/zword-scene-2027-avx-instructions-gate.json` |
| `InitInstance` decompilation (existing) | `evidence/raw/zword-scene-2027-decompile-0x140019ef0.txt` |
| `isAvx2Supported` = `IsProcessorFeaturePresent(40)` | `evidence/raw/zword-iqlib-2027-isAvx2Supported.txt` |
| iQLib AVX2 text is a `Risk` description | `evidence/raw/zword-iqlib-2027-avx-findstring.json` |
| `logHardwareInformation` (logs only, no dialog) | `evidence/raw/zword-scene-2027-decompile-0x14002f230.txt` |
| Probe self-test (positive + KUSD agreement) | `evidence/raw/avx2-probe-kaps-i7-selftest.json` |
| Copy apply / verify reports | `evidence/raw/avx2-patch-2027-test-copy.json`, `…-test-copy-verify.json` |
| Vendor-image apply report | `evidence/raw/avx2-patch-2027-test-vendor.json` |
| Copy-test artifacts (gitignored) | `extracted/avx2-patch-2027/SCENE.exe`, `SCENE-vendor.exe`, their `.bak-avx2-20261226` backups, `SCENE-badsite.exe`, `SCENE-corrupt.exe` |
| Negative-control probe (ud2) | `extracted/avx2-probe-selftest/probe_ud2.py` |
| Probe / patcher | `tools/probe_avx2_windows.py`, `tools/patch_scene_2027_avx2.py` |
| Related licence patch | `docs-rea/license-bypass-patch-2027.md`, `tools/patch_scene_2027_license.py` |

## Unknowns / next probes

- **Root cause of the zeroed 36..42 block is unconfirmed.** The OS-build
  hypothesis is now the leading one (§3.3) after the registry reads ruled out
  Hyper-V/VBS (§3.2). Probe a second 17763 host and a newer-build host to
  confirm; `bcdedit /enum {current}` on NEWSRV01 is still unread.
- **NEWSRV01 `--exec-test` passed** (§4.5), so the patch decision for that
  host is settled. Other Server 2019 hosts are not automatically covered —
  run the probe on each before patching.
- Whether SCENE's point-cloud/registration kernels use AVX2 unconditionally
  (vs. dispatching) is not verified. A VEX-instruction census in
  `SCENE.exe`/`iQLib.dll`/`PhotoCore.ComputeEngine.dll` would bound the
  post-bypass crash risk.
- Other AVX2 consumers in the tree (`tbb.dll`, `tbbmalloc.dll`, OpenCV in
  `FARO.RLY.3.4.0.dll` / `OrthophotoApp.dll`, `onnxruntime.dll`,
  `PhotoCore.ComputeEngine.dll`, `ailib.dll`) carry their own dispatch tables
  and their own "verify that both the operating system and the processor
  support Intel(R) AVX2…" messages. Whether any of them abort independently on
  Server 2019 is untested.
- Nothing was applied to any installed tree and no FARO binary was executed in
  this workstream; there is no runtime evidence for the patched image yet.
- The probe's `--exec-test` allocates RWX memory; AV/EDR may flag or block it.
  If it is blocked, that is an environment blocker to report, not a CPU result.
- Authenticode/PE checksum remain stale after patching by design.