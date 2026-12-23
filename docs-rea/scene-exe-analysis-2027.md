# `SCENE.exe` static analysis — FARO SCENE 2027.0.1.17980

- Target: `C:\Program Files\FARO\SCENE\2027.0.1.17980\SCENE.exe`
  (SHA-256 `e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf`,
  6,115,200 bytes, mtime 2026-12-03T11:09:26Z)
- Companion binary referenced: `iQLib.dll` 27,059,072 bytes, SHA-256
  `5b42c667d0690658028ef30dcf152862c76173d3229ff87a9a497c350a427526`
- Date: 2026-12-23
- Method: REA 7.2.0 pure-pe-parser evidence tools (`inspect_binary_hardening`,
  `inspect_pe_imports`, `inspect_pe_resources`, `inspect_pe_load_config`,
  `inspect_pe_overlay`, `inspect_pe_certificates`) + Zword 0.2.3 (`inspect`,
  `sweep-prepare`/`sweep-run`, `strings`, `find-string`) + Python cross-check
  (`evidence/raw/licence-2027-facts.json`, task 4 evidence). Static only;
  nothing was executed, loaded, patched or contacted.
- Evidence: REA IDs in the evidence table below; raw Zword outputs under
  `evidence/raw/zword-scene-2027-*.json`; machine snapshots
  `C:\Users\nitr0\install-snapshots\scene-new\{before,after}\`; install diff
  `evidence/raw/snapshot-diff-2027.json`; see also
  [`install-diff-2027.md`](install-diff-2027.md).
- Confidence: **observed** (PE headers/tables, resources, strings, certificate
  fields); **derived** (comparisons, counts, inferred hardening meaning);
  **inferred** (functional interpretation of licensing/update flow).

This is the 2027 counterpart of
[`scene-exe-analysis-2019.md`](scene-exe-analysis-2019.md).

## Identity and version resource

| Field | 2027.0.1.17980 | 2019.0.0.1457 (for comparison) |
|---|---|---|
| File size | **6,115,200 B** | 9,089,024 B |
| SHA-256 | `e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf` | `a08a51e4…b26ad849` |
| mtime / PE timestamp | mtime 2026-12-03T11:09:26Z; PE timestamp 2026-12-03T10:22:01Z (1796293321) | 2019-01-18; PE ts 1547… |
| FileVersion / ProductVersion | `15.0.1.17980-0` / `2027.0.1.17980` | `7.3.0.1457-0` / `2019.0.0.1457` |
| Company / OriginalFilename | FARO Technologies Inc. / `SCENE.exe` | same pattern |
| Machine / subsystem | x86-64 (`0x8664`), Windows GUI, image base `0x140000000` | x86-64, GUI, same base |
| Linker | 14.44 | — |
| Entry point | `0x140249cf8` (`WinMainCRTStartup`, Zword inferred via CRT pattern) | — |
| Checksum | `0x005e33b7` (computed matches stored) | — |
| Rich header entries | 17 | — |

The version resource uses ProductName `SCENE`, Copyright `(c) 2026`. Zword's
`inspect` status is `partial` because its import reader stops after 4,096
imports for role/entry naming (`diagnostics` in
`evidence/raw/zword-scene-2027-inspect.json`).

## PE layout (7 sections)

| Section | VA | Raw offset | Raw size | Notes |
|---|---|---|---|---|
| `.text` | `0x140001000` | `0x400` (1,024) | 2,527,232 | 2019: ~3.1 MB |
| `.rdata` | `0x14026a000` | 2,528,256 | 1,165,312 | |
| `.data` | `0x140387000` | 3,693,568 | 141,312 | |
| `.pdata` | `0x1403c3000` | 3,834,880 | 96,256 | exception directory; ~8,021 × 12 B entries if packed (derived) |
| `_RDATA` | `0x1403db000` | 3,931,136 | 78,848 | |
| `.rsrc` | `0x1403ef000` | 4,009,984 | 2,035,712 | 445 resources |
| `.reloc` | `0x1405e0000` | 6,045,696 | 57,344 | base relocations (ASLR-compatible) |

Image end 6,103,040 B; file size 6,115,200 B; **12,160 B overlay = Authenticode
certificate table only** (`inspect_pe_overlay`). 2019 layout had 10 sections
including `.idata`, `.didat`, `.gfids`, `.tls`, `.00cfg`, and no `.reloc`/signed
overlay. 2027 imports live in the standard data directories (no separate
`.idata`/`.didat`), and there is no `.gfids`/`.00cfg`/`.tls`.

## Hardening, signing and debug record

| Property | 2027 (observed unless marked) | 2019 |
|---|---|---|
| `DYNAMIC_BASE` (ASLR) | **enabled** (`DllCharacteristics` bit 0x40 set; `.reloc` present) | **off** |
| `HIGH_ENTROPY_VA` | enabled | enabled |
| `NX_COMPAT` | enabled | enabled |
| `GUARD_CF` DllCharacteristics bit | **disabled** (0x4000 clear) | enabled |
| CFG linker claim | `GuardFlags = 0x100` (only `IMAGE_GUARD_CF_INSTRUMENTED`), `guard_cf_function_table` null / count 0 | CFG-instrumented with `.gfids` + `.00cfg` |
| Load-config size | 320 B; security cookie `0x1403891c0`; CFG check/dispatch/XFG pointers at `0x1402728d0`/`0x1402728d8`/`0x1402728e0` | recorded |
| ForceIntegrity | disabled | — |
| TLS callbacks | **0** (no TLS directory in Zword inspect / empty callback array) | 0 |
| Authenticode | **present** — certificate table 12,160 B at file offset 6,103,040 (`pkcs7`, type 2) | **absent** |
| Debug directory | present: CodeView (RSDS), VC feature, POGO | not recorded in 2019 profile |

**Signer (from `inspect_pe_certificates`):** subject `CN=FARO Technologies,
Inc.` (Private Organization, Florida, `P92000014247`), serial
`0141aad55eecde5a59e94650689fc956`, valid 2026-06-24 → 2027-05-23, issuer
`DigiCert Trusted G4 Code Signing RSA4096 SHA384 2021 CA1`, chain root
`DigiCert Trusted Root G4`. Digest algorithm SHA-256; signer unsigned attribute
OID `1.3.6.1.4.1.311.3.3.1` present (content not decoded). Signature validity
and timestamp contents were **not cryptographically verified** (parser
limitation).

**PDB path leak (observed in debug record and Zword `inspect`):**
`C:\Dev\BuildAgent\work\87ba3ea94c3eb191\ScanSoftware\Release.x64\iQScene.pdb`,
CodeView GUID `4D16C448-01D4-4A8A-AC68-F57FCAE7ACF8`, age 1. The PDB is not
present beside the binary (`searched: input_dir → absent`; original path
refused as outside symbol roots). Zword also found many embedded build source
paths in `.rdata`/strings, e.g.
`C:\Dev\BuildAgent\work\87ba3ea94c3eb191\ScanSoftware\FAROScene\App\UpdateChecker.cpp`,
`…\FAROScene\App\App.cpp`, `…\FAROScene\App\ProjectSelector.cpp` (string query
`FARO`, see `zword-scene-2027-strings-*.json`).

## Imports (40 DLL entries: 39 static + 1 delay-load; 4,339 imports + 17 delay)

REA `inspect_pe_imports` summary (parent evidence
`ev_6c39fc8e55d66cbd3fa1ed1c19f6552f41fa42bd2e0571c38d7843243af3141c`):
coverage complete, 40 DLL entries, 4,339 standard imports and 17 delay-load
imports. `imphash` is `null` (pefile's 8,192-thunk cap reached at descriptor
26; parser limitation).

| Count | DLL | 2019 count |
|---|---|---|
| 1,769 | `iQLib.dll` | 1,892 |
| 953 | `mfc140u.dll` | 1,022 |
| 759 | `iQ3d.dll` | 715 |
| 180 | `MSVCP140.dll` | 197 |
| 126 | `LSBase.dll` | 149 |
| 113 | `USER32.dll` | 94 |
| 92 | `KERNEL32.dll` | 91 |
| 68 | `iQBase.dll` | 54 |
| 30 | `libcef.dll` | (was in 2019 too, count differs) |
| 23 | `GDI32.dll` | 26 |
| 22 | `api-ms-win-crt-runtime-l1-1-0.dll` | 27 |
| 17 | `Scene_Interfaces.dll` (**delay-load**) | delay-load 17 |
| 15 | `Logging.dll`, `LSLib2.dll` | — |
| 14 | `Core.dll`, `VCRUNTIME140.dll` | `Core.dll` 38 |
| 13 | `SceneScanPlugin.dll`, `opencv_world4.dll` | — |
| 10 | `COMCTL32.dll` | — |
| 9 | `mimalloc.dll` | — |
| 8 | `SHELL32.dll` | — |
| 6 | `HandlerLib.dll` | — |
| 5 | `HttpLib.dll`, `WebAPI.dll` | — |
| 4 | `ADVAPI32.dll`, 3 `ServiceLib.dll`, 3 `WINSPOOL.DRV`, 2 `MSIMG32.dll`, 2 `ole32.dll`, 1 `dwmapi.dll`, 1 `MeshLib.dll`, 1 `VCRUNTIME140_1.dll` | — |

Other imports are the UCRT api-set stubs (convert/heap/stdio/filesystem/math/
time/locale, 2–20 each). **`DeCapSDK.dll` delay-load (3 imports in 2019) is
gone**; `Scene_Interfaces.dll` (17) is the only delay-load DLL now.

**Exports (new):** `pe.exports` in `evidence/raw/licence-2027-facts.json`
reports **537 named C++ exports**, export DLL name `iQScene.exe` (e.g.
`??0CApp2dView@@IEAA@XZ`, `??0CApp3dView@@IEAA@…`, `??0HtmlOverlay@iQ@@…`,
`??0HtmlToPdfService@iQ@@…`, `??0RemoteConfigFactory@@…`,
`??0UploadFileFactory@@…`). Only the first 20 sorted names were stored in the
facts JSON (full count 537); the 2019 profile reported no export table. The
purpose of exporting 537 app-internal symbols (plugin/embedding host?) is an
open question.

**No HASP/Sentinel static imports:** the facts pass confirms `SCENE.exe`
imports no `hasp_windows_x64_*.dll` / `haspvlib_*.dll` / `sntl_adminapi*` DLL.
`iQLib.dll` imports 53 DLLs and also **does not** statically import any
HASP/Sentinel DLL (2019 `iQLib.dll` imported 22 HASP ordinals). The large
ordinal counts (953 in `SCENE.exe`, 704 in `iQLib.dll`) are
`mfc140u.dll` / system DLL ordinals, not HASP ordinals
(`evidence/raw/licence-2027-facts.json` `ordinal_import_note`).

## Resources (445 resources, 462 directory entries)

`inspect_pe_resources` summary
(`ev_2be15ef32d516840279fb9b27f065a6899c8553568018995a96c80878e5c7de4`):
16 resource types, 3 languages (1033: 433, 1031: 8, 0: 4).

| Type | 2027 count | 2019 count (per 2019 doc) |
|---|---|---|
| RT_ICON (id 3) | 108 | 118 |
| RT_GROUP_ICON (id 14) | 17 | 18 icon groups |
| RT_CURSOR (id 1) / RT_GROUP_CURSOR (id 12) | 17 / 17 | 14 cursors |
| RT_BITMAP (id 2) | 32 | 37 |
| RT_MENU (id 4) | 63 | 69 |
| RT_DIALOG (id 5) | 56 | 57 |
| RT_STRING (id 6) | 103 | 94 string tables |
| RT_ACCELERATOR (id 9) | 1 | 1 |
| RT_VERSION (id 16) / RT_MANIFEST (id 24) | 1 / 1 | 1 / 1 |
| Named `AFX_DIALOG_LAYOUT` / `METADATA` / `TRANSLATION` | 4 / 5 / 1 | present |
| Numeric custom types 240 / 241 | 4 / 15 | present (DLGINIT etc.) |

The 2027 summary has no named `REGISTRY`/`TYPELIB` type rows (2019 had them);
it is not yet verified whether the data moved into types 240/241 or was
removed. The `.rsrc` section also holds the iQ command XML and MFC string
tables; `ID_LICENSE_MANAGER` / `ID_PRODUCT_ACTIVATION` appear there (below).

## Strings and licence/update flow (Zword)

Zword `strings` coverage: **52,687** strings (47,071 ASCII, 2,721 UTF-8,
2,895 UTF-16LE; `evidence/raw/zword-scene-2027-inspect.json` and
`zword-scene-2027-strings-licens.json`). `sweep-prepare` found 14,043 function
candidates; `sweep-run --all --workers 8` finished in 8.8 s with 12,979
complete, 1,064 partial, 0 pending (discovery partial: unresolved
successors/indirect targets; `evidence/raw/zword-scene-2027-sweep.json`).

### Licence gate and license objects

| String / symbol | Address | Evidence |
|---|---|---|
| `iQ::startupLicenseGate` | `0x140286b48` | 3 refs, function `0x1400bf260` (Zword find-string) |
| `-forceSceneSeatLicense: skipping the classic license and asking Sphere XG for a seat. This is a test setting.` | `0x140286b60` | ref `0x1400bf260` |
| `-forceSceneSeatLicense is ignored: ` | `0x140277220` | ref function `0x140031ab0` |
| `A Sphere XG seat license was found, continuing start-up.` | `0x140286ad0` | string index |
| `The Sphere XG seat license was used last time, checking it first.` | `0x140286c40` | string index |
| `A classic license was found, the Sphere XG seat license is not used.` | `0x140286cd0` | string index |
| `A classic license was activated, continuing start-up.` | `0x140287170` | string index |
| `No license found, asking the user through the splash screen dialog.` | `0x140286fe0` | string index |
| `window.sceneLicenseDialog.update(` | `0x140285be0` | 2 refs, functions `0x1400b1eb0`, `0x1400b1d80`, `0x1400b1de0` |
| `SCENE is closing while the start-up license dialog is open.` | `0x140287070` | string index |
| `-forceSceneSeatLicense` / `reglicense` / `egLicense` fragments | `0x140274e20` / `0x1402738a0` / `0x140274ee8` | string index (substring runs) |

Mangled symbols in the string table identify the 2027 licence object model
(observed names, exported from `iQLib.dll` / imported by `SCENE.exe`):
`iQ::iQLicenseManager` (`the()`, `checkLicense`, `needsTrustedInfo`,
`canStoreTrustedInfo`, `report`), `iQ::LicensingToolManager` (`init`,
`loginMainProduct`, `loginMainProductOnce`, `useExternalLicenses`,
`supportsSceneSeatLicense`, `openLicenseManager`, `checkSceneSeatLicense`,
`signOffSceneSeatLicense`, `startSceneSeatLicenseMonitor`,
`lastUsedLicenseType`, `rememberLicenseType`, `discardSceneSeatVerdict`),
`iQ::StartupLicenseGate` (`activate`, `deactivate`, `isActive`, `wait`),
`iQ::DlgLicenseManager` (MFC dialog methods), plus
`iQ::runStartupLicenseGate` / `showStartupLicenseDialog`. Addresses are in
`evidence/raw/zword-scene-2027-strings-licens.json`.

The `ID_LICENSE_MANAGER` / `ID_PRODUCT_ACTIVATION` UI commands are still in
`.rsrc` XML (`ID_LICENSE_MANAGER" object="LicenseManager:Create"/>`,
`ID_PRODUCT_ACTIVATION" object="ProductActivation:Create"/>` at
`0x1403f59e8` / `0x1403f5de1`, plus their `#define`s at `0x140408a13` /
`0x14040e50a`); Zword's reference index has 0 resolved references for those
resource runs (function index partial).

### Update and network hints in `SCENE.exe`

| String | Address | Evidence |
|---|---|---|
| `https://farosoftwareupdate.websharecloud.com/scene/newVersions.json` | `0x140277110` | ref function `0x140019ef0` |
| `https://farosoftwareupdate.websharecloud.com/scene/sendUsageData.json` | `0x1402ae1d0` | string index (0 resolved refs; index partial) |
| `iQ::UpdateChecker::httpRequest`, `UpdateChecker: Http request to server of json file failed.`, `iQ::UpdateChecker::getVersionNumberFromJson` | around `0x1402ae…` | string index (query `update`) |
| `C:\Dev\BuildAgent\work\87ba3ea94c3eb191\ScanSoftware\FAROScene\App\UpdateChecker.cpp` | `0x140289…` (query `update`) | string index |
| `https://help.holobuilder.com/en/collections/9864205-sphere-xg`, `…/articles/9914790-create-sphere-xg-account-and-sign-in` | — | string index |
| `devtools://devtools`, `http://127.0.0.1:`, `http://localhost:` (CEF devtools/local service) | — | string index |

Endpoints were only read from the image; **no network request was made**.

## Interpretation (inferred)

- SCENE 2027 is a signed, ASLR-capable build with the same MFC + `iQLib` core
  plus a much larger Chromium/OpenCV/AI footprint, and a new licensing design:
  a **start-up license gate** that can use either a **classic license** or a
  **Sphere XG seat license** (with cached seat license, expiry reminder and
  `window.sceneLicenseDialog` UI), implemented around `iQ::LicensingToolManager`,
  `iQ::iQLicenseManager` and `iQ::StartupLicenseGate`.
- The classic HASP binding no longer sits in `SCENE.exe`/`iQLib.dll`: both have
  no static import of any HASP/Sentinel DLL in 2027. Licensing is now mediated
  by the separate `FARO Licensing Service` / `LicensingTool` components
  (`Faro.Licensing.Server.exe`, `hasp_windows_x64_79264.dll` copies under
  `ProgramData\FARO Technologies\InTouch`) plus the bundled
  `Faro.Licensing.Standalone.dll` bridge and the `LicensingTool\FARO.SCENE.LicensingTool.exe`
  child process; see [`licence-chain-2027.md`](licence-chain-2027.md).
- The update checker reads a version JSON and posts usage data to
  `farosoftwareupdate.websharecloud.com` (static strings only).

## Evidence table

| What | Evidence |
|---|---|
| Hardening | REA `ev_e035d893b2a6f1c88daa5c467bd2f6ecd38d202d3c91118cc8f80ebe0f8de68c` |
| Imports (parent + summary) | `ev_6c39fc8e55d66cbd3fa1ed1c19f6552f41fa42bd2e0571c38d7843243af3141c` / `ev_7b80d0194c76ffa0758742de865a9cb12e9818abfca3d8a51461375c91bb1675` |
| Resources (parent + summary) | `ev_2be15ef32d516840279fb9b27f065a6899c8553568018995a96c80878e5c7de4` / `ev_42425bf5ca383f0bddb97401208af5f69baf7233a0e948d7a96ef9becd5de9e2` |
| Load config / TLS | REA `ev_bc6c7c5670a73c7dc8905a23aa0e662db583dcc06491195dc3f2e0e471880586` |
| Overlay | REA `ev_aad92800afd81e4ba10fe16d4e6831a3c77c6f01a3e6c88c19e8642a4c726fd1` |
| Authenticode table | REA `ev_0bd2671d075efb4a201fb4718e0c3d23331cf37158e67c3d16032d7f543ca8ce` |
| Zword inspect (PDB, sections, checksum, entry) | `evidence/raw/zword-scene-2027-inspect.json` (binary id `e8ce4543…d743cf`) |
| Zword licence strings (73) | `evidence/raw/zword-scene-2027-strings-licens.json` |
| Zword find-string results (10 queries) | `evidence/raw/zword-scene-2027-find-strings.json` |
| Zword sweep result | `evidence/raw/zword-scene-2027-sweep.json` (sweep id `7146102ba558d9cda9eacafa34b08ad8e8d3c2a52cf186fa50fa102362eadb10`) |
| PE/hash/version/export facts for `SCENE.exe`, `iQLib.dll` and licensing DLLs | `evidence/raw/licence-2027-facts.json` |

## Unknowns / next probes

- Purpose of the **537 new `SCENE.exe` exports** (export DLL name `iQScene.exe`):
  plugin/automation surface or internal symbol visibility? Probe: dump full
  export table and find callers/plugins that import `SCENE.exe`.
- How the **classic license** is obtained when HASP is no longer statically
  linked into `iQLib.dll`: which DLL does `SCENE.exe`/`iQLib.dll` call
  (`Faro.Licensing.Standalone.dll`, `FARO.LGU.dll`, gRPC to
  `Faro.Licensing.Server.exe`)? Probe: imports of those two DLLs and strings
  around `LicensingToolManager::loginMainProduct`.
- What triggers/validates the **Sphere XG seat license** and what
  `SceneSeatLicenseCheck` fields contain (decompile `0x1400bf260` /
  `startSceneSeatLicenseMonitor` in the deep-dive workstream).
- Whether the Authenticode signature and timestamp actually verify (digest
  coverage, chain trust, timestamp signing time are unobserved by the parser).
- Whether `REGISTRY`/`TYPELIB` resource types were removed or renumbered into
  types 240/241; inspect `inspect_analysis_view` resource rows for names.
- Full `inspect_pe_imports` per-function rows (summary only was retained here)
  and an `imphash` computed outside pefile's 8,192-thunk limit for 2019↔2027
  comparison.
- `SCENE.exe` Ghidra decompilation was not attempted; Zword 0.2.3 decompile of
  `0x1400bf260` and `0x1400b1eb0` can replace it if detailed logic is needed.
