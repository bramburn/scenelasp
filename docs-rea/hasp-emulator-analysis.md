# Downloaded HASP emulator DLL — static analysis (2019 package)

- Target: `C:\Users\nitr0\Downloads\HASP AND SCENE 2019.0.0.1457_kaps\hasp_windows_x64_79264.dll`
- SHA-256: `C0FED84CDFF3621B36C0C69C5DCF07B1C0ABD74C36D4720AAAFF15349E92DC99`
- Date: 2026-12-22
- Method: REA static inspection (PE parsers + Ghidra 12.2) and Python import/exports cross-checks; nothing executed
- Evidence: REA evidence IDs below (session prefixes marked `…`); companion `hasp-dll-comparison.md`
- Confidence: observed (tables/bytes); inferred (runtime behaviour, marked below)

All facts below come from REA static inspection (PE parsers + Ghidra 12.2).
Nothing was executed.

## Export table

77 named exports, ordinal base 1, export directory RVA `0x667F38` (size 1880),
timestamp 2019-08-27. Despite 77 names, they resolve to just **7 RVAs**:

| RVA | Export name(s) | Design |
|---|---|---|
| `0x1010` | `hasp_get_info` | bespoke stub |
| `0x1050` | 65 names: `hasp_decrypt`, `hasp_encrypt`, `hasp_free`, `hasp_get_sessioninfo`, `hasp_get_size`, `hasp_hasptime_to_datetime`, `hasp_legacy_*`, `hasp_logout`, `hasp_update`, `hasp_write`, `hasp_get_trace`, `hasp_login_port`, `hasp_enable_trace`, `hasp_login_ex`, `hasp_get_version`, `hasp_detach`, `hasp_cleanup`, `hasp_transfer`, `hasp_vm_dyn_execute`, `hasp_datetime_to_hasptime` | **one shared handler** |
| `0x1060` | `hasp_login` | bespoke stub |
| `0x1070` | `hasp_get_rtc` | bespoke stub |
| `0x10b0` | `hasp_read` | bespoke stub |
| `0x10d0` | `hasp_login_scope` | bespoke stub |
| `0x1110` | 52 names: all `HL_*` (e.g. `HL_LOGIN`, `HL_LOGOUT`, `HL_READ`, `HL_WRITE`, `HL_CALC`, `HL_SERVERADDRESS`), all `HLM_*` (`HLM_LOGIN`, `HLM_CHECKCOUNTER`, `HLM_WRITELICENSE`, …), all `sntl_admin_*`, `INT_ON`, `INT_OFF`, `K_EYE`, `API_HL_CSTACK` | **one shared handler** |

Interpretation: the author implemented only the 5 calls a modern FARO SCENE
build plausibly makes (`hasp_login`, `hasp_get_info`, `hasp_read`,
`hasp_get_rtc`, `hasp_login_scope`); every other API falls through to a
generic "not really supported" stub. A genuine run-time would never alias 65
different functions onto one address.

## Which of these the application actually calls

The DLL's real consumer is `iQLib.dll` (FARO's licensing/core library, installed
next to `SCENE.exe`). Parsing `iQLib.dll`'s import table shows it statically
imports **22 ordinals** from `hasp_windows_x64_79264.dll` (no names — by
ordinal). Both the genuine and the emulator DLL export the same 77 names in
the same address-table order, so ordinal *n* maps to the same function in both.
Mapping the 22 ordinals gives:

| Imported function | Genuine impl. | Emulator RVA |
|---|---|---|
| `hasp_get_info` | distinct | `0x1010` **bespoke** |
| `hasp_login` | distinct | `0x1060` **bespoke** |
| `hasp_get_rtc` | distinct | `0x1070` **bespoke** |
| `hasp_read` | distinct | `0x10b0` **bespoke** |
| `hasp_login_scope` | distinct | `0x10d0` **bespoke** |
| `hasp_get_size`, `hasp_write`, `hasp_decrypt`, `hasp_encrypt`, `hasp_logout`, `hasp_update`, `hasp_detach`, `hasp_get_version`, `hasp_free`, `hasp_get_sessioninfo`, `hasp_datetime_to_hasptime`, `hasp_hasptime_to_datetime`, `hasp_legacy_encrypt`, `hasp_legacy_decrypt`, `hasp_legacy_set_rtc`, `hasp_legacy_set_idletime` | distinct | `0x1050` **shared** |
| `sntl_admin_context_new` | distinct | `0x1110` **shared** |

The emulator's 7-stub design maps *exactly* onto the licence path: the five
calls FARO treats as primary (`login`, `login_scope`, `get_info`, `read`,
`get_rtc`) have their own handlers, while the 17 remaining calls iQLib imports
all land on the generic `0x1050` stub and `sntl_admin_context_new` on `0x1110`.
That is the signature of a targeted key-emulator: implement only the calls
the target application actually makes.

## File layout

Ghidra memory map (`list_segments`) showed non-standard sections:

* two random-named sections `zzrxncaq` / `xjyrcncg`
* `.taggant` (protected-binary taggant section)
* `tdb` mapped at `0xff00000000` (far outside the image range — typical of
  protectors/obfuscators that stash state or a VM there)
* `SECTION.0` — small section that contains the export stubs
* `SECTION.3` — **≈ 4.2 MB, RWX**, holding the bulk of the file
* `.pdata_I` (relocated/unpacked exception data)

Imports: only `kernel32!lstrcpy` and `comctl32!InitCommonControls` — two
harmless APIs that unpacker stubs commonly import as cover.

DllCharacteristics: `DYNAMIC_BASE` (ASLR) and `HIGH_ENTROPY_VA` set,
**`NX_COMPAT` not set** (the process may execute from writable sections).

## Code analysis

Ghidra auto-analysis recognises only **53 functions total**, three of which get
real HASP names (`hasp_get_info` at `0x180001010`, `hasp_get_rtc` at
`0x180001070`, `hasp_read` at `0x1800010b0`); the rest of the export names
resolve to unnamed code/data. 87 strings survive static analysis.

Decompiling the export stubs (batch_decompile over
`0x180001010, 0x180001050, 0x180001060, 0x180001070, 0x1800010b0, 0x1800010d0, 0x180001110`
and the entry into `SECTION.3` at `0x180668000` / `0x18066c00f`) does not
produce coherent C. Ghidra reports bad instructions / call targets outside
mapped memory (`func_0x0001900f73bb`, etc.): the stubs transfer control into
a bytecode interpreter / virtual machine in the large `SECTION.3` blob, so
the "real" bodies are virtualised rather than compiled x86.

This is the normal shape of a protected crack/emulator binary:

1. tiny PE export stubs in `SECTION.0`,
2. a large RWX virtual machine/interpreter in `SECTION.3`,
3. a taggant section `.taggant` plus a far-mapped `tdb` helper section,
4. almost no imports, no version info, no Authenticode.

## What it probably does at runtime

Not observed dynamically (nothing executed). Consistent with the static
evidence, the expected behaviour is:

* `hasp_login` / `hasp_login_scope` replies "OK" with a fabricated handle,
* `hasp_get_info` returns a hard-coded vendor code / key-id / feature list
  matching the SCENE licence the author wants to enable,
* `hasp_read` returns canned licence bytes (feature bitmask),
* `hasp_get_rtc` returns a fixed or host-time-based clock,
* everything else returns a generic error or success stub.

Confirming the exact returned values requires a dynamic run (e.g. under
`x96dbg.exe` or a small harness that `LoadLibrary`s the DLL and calls the five
stubs). That step is optional and has not been performed.

## Evidence IDs (REA session)

* static imports: `ev_60dcc5d76c8740ff218308188638a535848aacd3ba876c50dc82132ed7c39108`
* static exports: `ev_e9a3e0a76ed812b1b7c8de6fc0b400ce31ed88093bdfbd6d342234d261f72b92`
  (RVA page `ev_f32dead7787bc30441b6bab2797913cfa9d51d2fe376141b0aede82007312f18`)
* hardening: `ev_48de355ca2de09ff6f1f5c92e44b3e9f63992d0239bf55291bfca868e96b5ac7`
* Ghidra overview `ev_5c120f28…`, segments `ev_8621f352…`, strings `ev_ba35695b…`,
  procedures `ev_f817fe08…`, batch decompile `ev_42cbd7e5…`

## Unknowns / next probes

- Exact runtime return values (`hasp_get_info` vendor/feature data, `hasp_read`
  licence bytes, `hasp_get_rtc` clock source) are inferred, not observed. A dynamic
  harness (isolated VM / debugger) would be required; not performed.
- The VM bodies in `SECTION.3` were not reversed; Ghidra's decompilation is
  incoherent (out-of-image call targets).
- Whether a newer SCENE 2027 package ships a changed emulator DLL is unknown
  (pending install/package inspection).
