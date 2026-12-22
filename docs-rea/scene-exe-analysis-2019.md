# `SCENE.exe` static analysis — licensing chain (FARO SCENE 2019.0.0.1457)

- Target: `C:\Program Files\FARO\SCENE\SCENE.exe` (2019 install; uninstalled 2026-12-22)
- SHA-256: `a08a51e475adeebebffb59d8ca30c4210ade035a29e3a7eee1650827b26ad849`
- Date: 2026-12-22
- Method: REA static PE parsers (layout, hardening, imports, delay imports, resources, load-config, overlay, file strings) + independent Python PE cross-checks; Ghidra 12.2 attempted but did not complete (see below); nothing executed
- Evidence: REA evidence IDs below; raw machine snapshots `C:\Users\nitr0\install-snapshots\scene2019-2019.0.0.1457\{before,after}\`
- Confidence: observed (PE tables/resources/strings); inferred (functional picture)

Target: `C:\Program Files\FARO\SCENE\SCENE.exe`

| | |
|---|---|
| Size | 9,089,024 bytes |
| SHA-256 | `a08a51e475adeebebffb59d8ca30c4210ade035a29e3a7eee1650827b26ad849` |
| mtime | 2019-01-18 16:47:38 UTC |
| Format | PE32+ (x86-64), image base `0x140000000`, MFC application |
| Version resource | File 7.3.0.1457-0, Product 2019.0.0.1457, "SCENE Application", FARO Technologies Inc. |
| Signature | **none** (no security directory / no Authenticode) |
| Overlay | none (image end == file end) |

## How it was analysed

REA static inspection (REA's pure PE parsers: binary layout / hardening / imports /
resources / load-config / overlay / file strings) plus independent Python
cross-checks for exact section and import tables.

**Limitation:** the Ghidra provider (Ghidra 12.2) opened the file but could not
finish its auto-analysis / string inventory inside the MCP client request window
(repeated `search_strings` timeouts on this 9 MB MFC image), so **no decompiled
function bodies for `SCENE.exe` are included**. `rizin` and GNU `objdump` are not
installed on this host (REA refused rizin cleanly, no install was requested), so
no disassembly of `SCENE.exe` itself was produced either. All findings below are
therefore structural + string + import-graph facts, and the functional story is
completed by the *consumer/provider* analysis of `iQLib.dll` and the HASP DLLs
(docs 02 and 03).

## PE layout

| Section | VA | Virtual size | Raw offset | Raw size |
|---|---|---|---|---|
| `.text` | `0x1000` | `0x3127D0` (~3.1 MB) | `0x400` | `0x312800` |
| `.rdata` | `0x314000` | `0x151518` | `0x312C00` | `0x151600` |
| `.data` | `0x466000` | `0x392C9` | `0x464200` | `0x1E400` |
| `.pdata` | `0x4A0000` | `0x20F28` | `0x482600` | `0x21000` |
| `.idata` | `0x4C1000` | `0x597D7` | `0x4A3600` | `0x59800` |
| `.didat` (delay imports) | `0x51B000` | `0xCF9` | `0x4FCE00` | `0xE00` |
| `.gfids` (CFG) | `0x51C000` | `0x179` | `0x4FDC00` | `0x200` |
| `.tls` | `0x51D000` | `0x309` | `0x4FDE00` | `0x400` |
| `.00cfg` | `0x51E000` | `0x11B` | `0x4FE200` | `0x200` |
| `.rsrc` | `0x51F000` | `0x3ACB80` (~3.7 MB) | `0x4FE400` | `0x3ACC00` |

Hardening (`inspect_binary_hardening`): PIE/ASLR **off** (`DYNAMIC_BASE` not set),
`HIGH_ENTROPY_VA` on, **NX_COMPAT on**, CFG-instrumented (`.gfids` +
`.00cfg`), no `/GS` proof recoverable, no TLS callbacks (`inspect_pe_load_config`
returned an empty callback array), unsigned.

`.pdata` (0x4A0000–0x4C0F28 = 134,952 bytes / 12 bytes per `RUNTIME_FUNCTION`)
is consistent with roughly **11,000 functions** — this is a large C++ codebase,
not a small wrapper.

## Resources (454 resources, 461 directory entries)

Classic MFC desktop app: 18 icon groups, 118 icons, 14 cursors, 37 bitmaps,
69 menus, 57 dialogs, 94 string tables, 1 accelerator table, 1 manifest,
1 version info. It also carries non-standard resource types named `METADATA`,
`REGISTRY`, `TYPELIB`, `TRANSLATION`, `AFX_DIALOG_LAYOUT`, plus IDs 240/241
(DLGINIT blocks) — i.e. a COM type library, self-registration script and the
MFC dialog initialisation tables.

The `.rsrc` section also holds Faro's in-house UI command description XML
(the dialog/menu model used by the `iQ*` framework), which is where the
licence UI strings appear.

## Imports (4,514 imports from 36 DLLs; 2 delay-load DLLs)

| Count | DLL |
|---|---|
| 1,892 | `iQLib.dll` (FARO core + licensing library) |
| 1,022 | `mfc140u.dll` |
| 715 | `iQ3d.dll` |
| 197 | `MSVCP140.dll` |
| 149 | `LSBase.dll` |
| 94 | `USER32.dll` |
| 91 | `KERNEL32.dll` |
| 54 | `iQBase.dll` |
| 38 | `Core.dll` |
| 30 | `LSLib2.dll` |
| 27 | `api-ms-win-crt-runtime-l1-1-0.dll` |
| 26 | `GDI32.dll` |
| 23 | `api-ms-win-crt-stdio-l1-1-0.dll` |
| 20 | `OLEAUT32.dll` |

Then `Core_API`, `Scene_Interfaces`, `Xerces`, `MSVCP/msvcr`, etc.
Delay-load: `Scene_Interfaces.dll` (17) and `DeCapSDK.dll` (3).

**`SCENE.exe` does not import `hasp_windows_x64_79264.dll` at all.** It never
touches the HASP runtime directly. Licensing is fully delegated to
`iQLib.dll` (see next section). `SCENE.exe` imports **1,892 symbols** from
`iQLib.dll` — the largest single import source by far, including the entire
licensing API under namespace `iQv7m3p0i1457t0` (= FARO's internal `iQ`
namespace `7.m3.p0 i1457`, i.e. 7.3.0.1457).

### Licensing-related classes exported by `iQLib.dll` and used by SCENE.exe

From the demangled imports of `SCENE.exe`:

| Class / function | Meaning |
|---|---|
| `HASP`, `HASPLm`, `HASPKey`, `HASPFeature`, `HASPLicense`, `HASPLicenseManager`, `HASPLicenseInfos` | object model wrapping one or more HASP keys, their features and licences |
| `HASP::getInstance()`, `HASP::logoutAllFeatures()`, `HASP::getSecondsLeftInLicense()` | singleton session management, expiry |
| `HASPLicenseManager::addAvailableLicenses()`, `updateAllHASPKeysOnPC()`, `updateHASPKeys()`, `getNameofProduct()`, `getSCENEFeatureIDAsString()` | key enumeration / local licence discovery / feature ID ↔ name mapping |
| `HASPLicenseInfos::getProductKeysForLicense()` | product keys |
| `HASPFeature::getId()`, `HASPFeature::getTypeAsString()`, `HASPLicense::isUsable()`, `getKey()`, `getLicenseManager()`, `getFeature()`, `getSecondsLeftInLicense()` | feature/live licence inspection |
| `HASPLm::getHostName()`, `isLocal()` | local vs network (Sentinel network key) licence source |
| `HASPLicenseManager::sentinelLDK`, `HASPLicenseManager::update` | static string members (dialog text / URLs) |
| `DlgProductActivation`, `DlgLicenseManager` (constructed as `iQClass` in the UI command model: `<command id="ID_PRODUCT_ACTIVATION" object="ProductActivation:Create">`, `<command id="ID_LICENSE_MANAGER" object="LicenseManager:Create">`) | the "Product Activation" and "License Manager" dialogs (see `ID_LICENSE_MANAGER` / `ID_PRODUCT_ACTIVATION` in the string dump) |

`SCENE.exe` string dump (23,520 UTF-8 strings from `inspect_file_strings`)
contains the licence UI vocabulary, e.g.:

```
ID_LICENSE_MANAGER, ID_PRODUCT_ACTIVATION, ID_TRANSFER_LICENSE,
IDC_AVAILABLE_LICENSES_LIST, IDC_ACTIVATE, IDC_TRANSFER_LICENSE,
IDS_HASP_LM_KEY_UNKNOWN, IDS_HASP_LM_LICENSE_FOR, IDS_HASP_LM_COL_FEATURE,
IDS_HASP_LM_COL_PRODUCTKEY, IDS_HASP_LM_COL_STOREDON, IDS_HASP_LM_COL_TYPE,
IDS_HASP_LM_TIME_UNLIMITED, IDS_HASP_LM_ADD_LIC, IDS_HASP_LM_REFRESH_LIST,
IDS_HASP_LM_UPDATE_LIC, IDS_HASP_LM_UPDATE_PROCEED,
IDS_HASP_UPDATE_LICENSE_SUCC{, _NO_LIC}, IDS_HASP_UPDATE_PROGRESS_BAR,
IDS_INFO_LICENSE_EXPIRED, IDS_INFO_LICENSE_TIME, IDS_UPDATE_LICENSE
```

and the corresponding command-model entries (`<grant object="LicenseManager:Create"/>`,
`<grant object="ProductActivation:Create"/>`), i.e. the licence dialogs are
iQ "object commands" registered in the resource XML.

## The licensing chain (end to end)

```
SCENE.exe  (UI, MFC, resources, embedded Chromium via libcef.dll)
    │  imports 22 licensing methods of the iQ namespace from iQLib.dll
    ▼
iQLib.dll  (42,266,624 bytes — FARO core library + HASPLicenseManager)
    │  static imports 22 ordinals from hasp_windows_x64_79264.dll
    ▼
hasp_windows_x64_79264.dll  (Sentinel HASP runtime — 77 exports)
    │
    ├─ genuine runtime (4.6 MB): 77 distinct implementations, 142 imports,
    │    calls into the HASP driver / haspvlib_79264.dll / Sentinel LDK store
    └─ emulator replacement (2.4 MB, doc 03): 77 names → 7 stubs, 2 imports,
         VM/packer sections, canned answers for login/get_info/read/get_rtc/login_scope
```

Supporting files:

* `C:\Program Files (x86)\Common Files\Aladdin Shared\HASP\haspvlib_79264.dll`
  (760,832 B) — vendor library (vendor code 79264 = FARO).
* `…\HASP\vendors\FARO_SCENE_79264_2019.0.0.1457.xml` — vendor/feature
  catalogue; the feature IDs the app asks for are, among others,
  `20075 SCENE_BASE_2019.0`, `21075 SCENE_PROCESS_BASE_2019.0`, and the
  2018.x / RevEng / Zone / AsBuilt feature families.
* `C:\ProgramData\SafeNet Sentinel\Sentinel LDK\d24bd63d-…\` — Sentinel LDK
  container store created by the installer (29 obfuscated files).
* `haspdinst.exe` (17.6 MB) — HASP installer helper shipped inside the FARO
  folder; `aksdrvsetup.log` shows it ran, could not start `hasplms`
  (error 1060), and the bundled provisional `.v2c` licence failed with error 33.
  So the runtime is installed **without a licence**.

## Functional picture of `SCENE.exe`

* FARO SCENE is a 3-D laser-scan registration/cleaning application. The binary
  is an MFC 14 (`mfc140u.dll`) desktop shell that uses FARO's own `iQ*`
  framework (`iQLib.dll`, `iQ3d.dll`, `iQBase.dll`, `LSBase.dll`, `Core.dll`,
  `LSLib2.dll`, `MeshLib.dll`, `SFMPlugin.dll` …) for scene/document handling,
  3-D viewing and processing, and `opencv_world300.dll` / `Ceres.dll` for
  computer vision / bundle adjustment.
* `libcef.dll` (~70 MB) + CEF resources (present in the install directory)
  embed Chromium for the online/web-based parts (FARO web pages, cloud upload,
  licence/product activation web UI); `WINHTTP.dll` is imported by `iQLib.dll`
  for network calls.
* `FaroRUS.exe` (FARO Remote Update/Registration tool) is a second HASP client
  in the same folder (it calls HASP APIs directly, unlike `SCENE.exe`).
* Imported Windows APIs of note in `SCENE.exe`: `CRYPT32`, `WINHTTP`,
  `IPHLPAPI`, `NETAPI32`, `WS2_32` (via iQLib), `VERSION`, `SHELL32`,
  `ADVAPI32`, `ole32/OLEAUT32`, `gdiplus`, `COMCTL32`.

## Evidence IDs (REA session)

| Fact | Evidence ID |
|---|---|
| PE overlay | `ev_570b9a50…` |
| Hardening | `ev_6075b06b…` |
| Load config / TLS callbacks | `ev_583e9160…` |
| Overlay + certificate summary | `ev_40bf1a8e…` |
| Imports summary | `ev_9393d972…` (parent `ev_5ae0b161…`) |
| Resources | parent `ev_10f989145078a14a676f1f3672e782e3712d27c9929898f290c638f7197a8ef8` |
| File strings (23,520) | `ev_dd059390…` |
| iQLib.dll imports summary | parent `ev_914426586a3b5900586d0d3a96c9d5776f58c3b9d7fcd07db04378aae324156d`, summary `ev_e0ddabd31e279bfea9e99b244eb465c8b80d03997603d2093a2051baa18ff9fb` |

IDs containing `…` are prefixes only (recorded during the session before the
REA investigation registry was reset on closing the Ghidra session). All facts
are reproducible from the on-disk files; see README.

Cross-checks done in Python (not REA Evidence, same binary hashes):

* `SCENE.exe` import table: 36 DLLs, 4,514 imports + 2 delay-load DLLs.
* `iQLib.dll`: 40 import descriptors, including `hasp_windows_x64_79264.dll`
  imported purely by ordinal — 22 ordinals (1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,22,23,24,25,69),
  which resolve to the 22 functions listed in `hasp-emulator-analysis.md`.

## Unknowns / next probes

- **No decompiled `SCENE.exe` function bodies yet** for 2019: REA Ghidra 12.2
  analysis did not finish inside the client request window (`search_strings` timeouts
  on the 9 MB MFC image) and `rizin`/`objdump` were unavailable. Use Zword 0.2.3
  (`C:\dev\zword\zword.exe`, skill `zword`) to decompile `SCENE.exe` and its
  licence handlers (`find-string "ID_LICENSE_MANAGER"`, `callers`, `xrefs`, sweeps)
  when revisiting this or the 2027 build.
- The licence activation / update network endpoints were not located in 2019;
  strings and imports of `iQLib.dll`/`FaroRUS.exe`/`libcef.dll` were not mined for
  URLs in this pass.
- No runtime execution of SCENE.exe or the HASP emulator was observed; the
  activation dialogs, `HASP::getInstance` flows and returned licence values are
  inferred from names/imports.
