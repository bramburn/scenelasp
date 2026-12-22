# HASP runtime DLL comparison (2019 package vs installed runtime)

- Targets:
  - downloaded `hasp_windows_x64_79264.dll`, SHA-256 `C0FED84CDFF3621B36C0C69C5DCF07B1C0ABD74C36D4720AAAFF15349E92DC99`
  - installed `C:\Program Files\FARO\SCENE\hasp_windows_x64_79264.dll`, SHA-256 `B5465B128FCAFABE66BEB41D31CF0B1EA064C80104A3D1F06220392A939B51A4`
- Date: 2026-12-22
- Method: REA static PE inspection (layout, exports, imports, resources, hardening, strings) plus independent Python PE table cross-checks; nothing executed
- Evidence: `C:\Users\nitr0\install-snapshots\scene2019-2019.0.0.1457\{before,after}\`; companion deep-dive `hasp-emulator-analysis.md`
- Confidence: observed (table facts); inferred (behaviour/role), marked below

Two files share the exact name `hasp_windows_x64_79264.dll`:

| | Downloaded (installer folder) | Installed (SCENE folder) |
|---|---|---|
| Path | `C:\Users\nitr0\Downloads\HASP AND SCENE 2019.0.0.1457_kaps\hasp_windows_x64_79264.dll` | `C:\Program Files\FARO\SCENE\hasp_windows_x64_79264.dll` |
| Size | 2,435,584 bytes (2.3 MB) | 4,695,040 bytes (4.5 MB) |
| SHA-256 | `C0FED84CDFF3621B36C0C69C5DCF07B1C0ABD74C36D4720AAAFF15349E92DC99` | `B5465B128FCAFABE66BEB41D31CF0B1EA064C80104A3D1F06220392A939B51A4` |
| mtime (UTC) | 2019-09-15 14:16:24 | 2019-01-18 16:11:58 |
| PE timestamp (export dir) | 1566923266 → **2019-08-27** | 1503297784 → **2017-08-21** |
| Version resource | **none** | `7.60.1.70448`, SafeNet, Inc., `RuntimeExternalAPI` |
| Image base | `0x180000000` | `0x2000000` |
| Imported DLLs | **2** (`kernel32!lstrcpy`, `comctl32!InitCommonControls`) | **142 imports** from KERNEL32 (imphash `a7fe8c6873fb530ebaf100e34e66ea12`) |
| Exports | 77 names | 77 **same** names |
| Export → code | 77 names → **7 shared stub addresses** | 77 names → **77 distinct addresses** (`0x20b8152`…`0x2320d9b`) |
| DllCharacteristics | DYNAMIC_BASE + HIGH_ENTROPY_VA on, **NX_COMPAT off** | DYNAMIC_BASE off, HIGH_ENTROPY_VA off, **NX off** |
| Ghidra functions recognized | 53 (only 3 named: `hasp_get_info`, `hasp_get_rtc`, `hasp_read`) | large vendor image (not enumerated — inventory exceeded a single request) |
| Ghidra strings | 87 | — |
| Section names | random 8-char (`zzrxncaq`, `xjyrcncg`), `.taggant`, `tdb`, `SECTION.0`, `SECTION.3` (≈4.2 MB RWX), `.pdata_I` | normal vendor layout |

## What this means in plain words

The installed DLL is the **genuine SafeNet Sentinel HASP run-time**: a big, ordinary
Windows DLL where every one of its 77 exported functions has its own real
implementation, it imports 142 normal Windows APIs, and it carries an official
version stamp from SafeNet.

The downloaded DLL is **not that file**. It is a rewrite that pretends to be the
HASP run-time:

* It exports the **same 77 function names** so that programs expecting the HASP
  API still find them.
* But those 77 names point at only **7 tiny stubs**:
  * `hasp_get_info` (0x1010)
  * `hasp_login` (0x1060)
  * `hasp_get_rtc` (0x1070)
  * `hasp_read` (0x10b0)
  * `hasp_login_scope` (0x10d0)
  * 65 other `hasp_*` names **all sharing one address 0x1050**
  * 52 legacy `HL_*` / `HLM_*` / `sntl_admin_*` names **all sharing one address 0x1110**
* Its section table uses random names and an executor/VM-style layout
  (`SECTION.0` small stub section, `SECTION.3` ≈ 4.2 MB RWX, plus a `tdb`
  section mapped at `0xff00000000`), it imports only two unrelated Windows APIs
  (`lstrcpy`, `InitCommonControls` — classic packer cover imports), and it has
  no version metadata.

The shared-address collapse is the decisive tell: a real library needs a distinct
implementation per API. Only something that behaves like a **fake key** — answering
the handful of calls the application actually makes, with canned values, and
failing everything else — looks like this. The folder name `…_kaps` (likely
"key emulator / crack package") is consistent with that.

## Conclusion (confidence: high)

* Installed copy = authentic SafeNet/Sentinel HASP run-time shipped by FARO.
* Downloaded copy = **patched/emulator replacement DLL** (a "HASP emulator" or
  bypass) that must be placed next to `SCENE.exe` to replace the genuine file.
  It is *not* a legitimate copy of the runtime and should be treated as
  untrusted third-party software (unsigned, packer/VM obfuscated).

## Unknowns / next probes

- Runtime behaviour of either DLL was not observed (static analysis only).
- The 2019 install was uninstalled before the 2027 install; a new comparison must
  be run against the 2027 installed DLL and any loose DLL shipped/downloaded with
  the 2027 package (pending installation completion).
- Whether the 2027 package reuses the same SafeNet runtime version or ships an
  updated `hasp_windows_x64_79264.dll` is unknown until then.
