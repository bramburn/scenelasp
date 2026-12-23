# Licensing chain — FARO SCENE 2027.0.1.17980

- Targets (all under `C:\Program Files\FARO\SCENE\2027.0.1.17980\` unless
  noted):
  - `SCENE.exe` 6,115,200 B, SHA-256
    `e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf`
  - `iQLib.dll` 27,059,072 B, SHA-256
    `5b42c667d0690658028ef30dcf152862c76173d3229ff87a9a497c350a427526`
  - `Faro.Licensing.Standalone.dll` 177,024 B, SHA-256
    `b6eded35643f906f5eec3195909bf170f0386222409278ba94bd3502a8d38fb7`
  - `LicensingTool\FARO.SCENE.LicensingTool.exe` 80,096 B, SHA-256
    `a6336d75831157ba358629b9ba41a2da9a1cd27d2ecf4f2d37f3673b75d449c6`
  - `LicensingTool\hasp_windows_x64_79264.dll` 4,795,392 B, SHA-256
    `621e5fb6c9b241116581a3a2c9feb1027d64549a310a9ca3c80cb7a6d5481198`
  - `C:\ProgramData\FARO Technologies\InTouch\Applications\Licensing Service\2.1.201\Faro.Licensing.Server.exe`
    177,664 B, SHA-256
    `b0490f4c1714915eacc7f0042992ee0c69217a1e85f95c635bf42ead669cb6c2`
  - `…\Licensing Service\2.1.201\hasp_windows_x64_79264.dll` 6,501,096 B,
    SHA-256 `cc6cf0af6c0a138bb8074c1404d4c5311680940564da8b3c245e8ec64b6535a4`
  - `C:\Program Files (x86)\Common Files\Aladdin Shared\HASP\haspvlib_79264.dll`
    806,632 B, SHA-256
    `5e6db66348c31c179c522ee695a8fb556e2e4fc3eb3a5a801f72c3e50a186d87`
  - `C:\Program Files (x86)\Common Files\Aladdin Shared\HASP\vendors\FARO_SCENE_79264_2019.0.0.1457.xml`
    21,565 B, SHA-256
    `50d3455a98e65612350dd135f6226843b6d91c9f08725bf9bc2c4fed5c9a698d`
- Date: 2026-12-23
- Method: static PE/import/export/version parsing with Python stdlib and REA
  evidence (`evidence/raw/licence-2027-facts.json`), Zword 0.2.3 string search
  (`evidence/raw/zword-scene-2027-*.json`), static reads of installed JSON/INI
  configuration files and snapshots. Nothing was executed, loaded, patched or
  contacted over the network.
- Evidence location: `evidence/raw/licence-2027-facts.json` (schema
  `scenelasp.licence-2027-facts.v1`, generated 2026-12-23T00:08:10Z);
  `evidence/raw/snapshot-diff-2027.json`; `evidence/raw/zword-scene-2027-*.json`;
  `docs-rea/install-diff-2027.md`; `docs-rea/scene-exe-analysis-2027.md`;
  `docs-rea/hasp-dll-comparison.md`; `docs-rea/hasp-emulator-analysis.md`.
- Confidence: **observed** (sizes, SHA-256, PE tables, strings, config values);
  **derived** (counts, comparisons, repository matches); **inferred** (runtime
  call flow from static imports/strings).

## 1. Summary

The 2027 licensing chain is layered and no longer links HASP directly into the
SCENE core:

1. `SCENE.exe` imports **1,769** functions from `iQLib.dll` (observed) and
   imports **no** HASP/Sentinel DLL.
2. `iQLib.dll` (26,943 exports, 53 imported DLLs) imports **no** HASP/Sentinel
   DLL either. Its only licensing-related import is the native
   **`Faro.Licensing.Standalone.dll`** (observed; 2019 `iQLib.dll` imported 22
   HASP ordinals directly).
3. `Faro.Licensing.Standalone.dll` is a native C++ RPC bridge: its strings and
   exports identify `FAROLicensingRPCClient::PipeClient`, `CreatePipe`,
   child-process launch/handshake JSON handling and the standalone tool
   `FARO.SCENE.LicensingTool.exe`. It does not import any HASP DLL itself
   (observed).
4. `LicensingTool\FARO.SCENE.LicensingTool.exe` is a .NET tool ("FARO
   Licensing Standalone Tool") shipped beside the managed
   `Faro.Licensing.Core/Sentinel/Ux.dll` (1.4.30.200) and the Sentinel LDK
   runtime `hasp_windows_x64_79264.dll` 7.90.1.84140 (77 exports),
   `apidsp_windows_x64.dll`, `hasp_net_windows.dll` and the `haspdinst.exe`
   8.13 installer (observed file facts; the launch/pipe relation is inferred
   from the bridge strings and filenames).
5. Separately, the `FARO Licensing Service` (`licensing.service`,
   `Faro.Licensing.Server.exe`, .NET 10 / gRPC) runs as a Windows service with
   its own modern Sentinel LDK 10.31 native stack (`hasp_windows_x64_79264.dll`
   10.31.1.196235, 6,501,096 B, 79 exports; `hasp_rt.exe` 32.0.1.196236;
   `sntl_adminapi_windows_x64.dll` 10.3.1.196236) and the `FARO Licensing
   Manager` GUI beside it. `appsettings.json` declares
   `UrlManagerLink = https://urlmanager.faro-cloud.com/api/v1`; the Sentinel
   `hasplm.ini` declares three `emsurl` values, including
   `https://faro.sentinelcloud.com` (observed text; not contacted).
6. The installed Sentinel HASP runtime in `Program Files (x86)\Common Files\Aladdin
   Shared\HASP` was refreshed to `hasplms.exe` 32.1.1.198361, `hasplmv.exe`
   32.1.1.198361 and `haspvlib_79264.dll` 10.31.1.196236 (from the 2019
   `haspvlib_79264.dll` 760,832 B). The **only vendor XML present is still the
   2019 file** `FARO_SCENE_79264_2019.0.0.1457.xml` (137 features, vendor 79264
   / AZXYA, no 2027/2026 feature names observed).

`FARO.LGU.dll` in the install directory is **not** a licensing DLL: its 3,868
exports are in namespace `LGU` and it imports `OPENGL32.dll` (observed).

## 2. Chain as observed / inferred

```
SCENE.exe  (e8ce4543…, 6,115,200 B)
  ├─ imports 1,769 × iQLib.dll
  └─ iQLib.dll  (5b42c667…, 27,059,072 B, 26,943 exports, 53 imported DLLs)
        └─ static import: Faro.Licensing.Standalone.dll (b6eded35…, 177,024 B, 109 exports)
              └─ FAROLicensingRPCClient::PipeClient  (stdio pipes, JSON handshake)
                    └─ spawns / talks to  LicensingTool\FARO.SCENE.LicensingTool.exe
                          (.NET, 80,096 B, "FARO Licensing Standalone Tool", 0.1.0.0)
                          ├─ Faro.Licensing.Core.dll / Sentinel.dll / Ux.dll / FARO.Presentation.dll
                          ├─ hasp_net_windows.dll                         (.NET 7.9)
                          ├─ sntl_adminapi_net_windows.dll + sntl_adminapi_windows_x64.dll (129,136 B)
                          ├─ hasp_windows_x64_79264.dll 7.90.1.84140      (77 exports)
                          └─ apidsp_windows_x64.dll 7.6.1.69948           (76 exports)

Parallel FARO service stack (Automatic, Running):
  Faro.Licensing.Server.exe  (b0490f4c…, 177,664 B, 2.1.201.0, .NET 10 apphost)
    ├─ Faro.Licensing.Server.dll / Service.Library.dll / Sentinel.dll / Core.dll (managed)
    ├─ hasp_windows_x64_79264.dll 10.31.1.196235   (6,501,096 B, 79 exports)
    ├─ hasp_windows_x64_2147484.dll 10.31.1.196235
    ├─ hasp_windows_x64_demo.dll / hasp_windows_demo.dll 10.31.1.196236
    ├─ hasp_rt.exe 32.0.1.196236, apidsp_windows_x64.dll 10.3.1.196236,
    │  sntl_adminapi_windows_x64.dll 10.3.1.196236 (6 exports)
    └─ configs: appsettings.json (UrlManagerLink), faroCdConfig.json, net10.0 runtimeconfig

Sentinel runtime / service:
  hasplms.exe 32.1.1.198361 (hasplms service, -run) + hasplmv.exe 32.1.1.198361
  haspvlib_79264.dll 10.31.1.196236 (vli_init/vli_get_version/vli_shutdown)
  hasplm.ini (EMS urls), vendors\FARO_SCENE_79264_2019.0.0.1457.xml (2019 only)
```

## 3. What changed from 2019

| Item | 2019.0.0.1457 (baseline) | 2027.0.1.17980 (observed) |
|---|---|---|
| `SCENE.exe` static HASP import | none | **none** |
| `iQLib.dll` HASP import | **22 ordinals** from `hasp_windows_x64_79264.dll` (1–17, 22–25, 69; e.g. 22 `hasp_get_info`, 23 `hasp_login_scope`, 24 `hasp_get_version`, 25 `hasp_detach`, 69 `sntl_admin_context_new`) | **0** HASP/Sentinel DLL imports; instead imports `Faro.Licensing.Standalone.dll` |
| `iQLib.dll` exports / size | 32,321 exports / 42,266,624 B | 26,943 exports / 27,059,072 B |
| App-dir `hasp_windows_x64_*.dll` | present (`hasp_windows_x64_79264.dll` 4,695,040 B, `b5465b12…`, 7.60.1.70448) | **absent in app dir**; two copies live under `LicensingTool\` (4,795,392 B, `621e5fb6…`, 7.90.1.84140) and the InTouch Licensing Service (6,501,096 B, `cc6cf0af…`, 10.31.1.196235) |
| `haspvlib_79264.dll` | 760,832 B `55a11f81…` | 806,632 B `5e6db663…`, 10.31.1.196236, 3 exports (`vli_*`) |
| `hasplms.exe` / `hasplmv.exe` | service failed to start in 2019 log (`aksdrvsetup.log`, error 1060) | `hasplms.exe` 14,331,112 B `4ae08fdc…` / `hasplmv.exe` 4,185,832 B `7d297b52…`, version 32.1.1.198361; `hasplms` service Automatic/Running after install (see `install-diff-2027.md`) |
| Vendor XML | `FARO_SCENE_79264_2019.0.0.1457.xml` (21,565 B, `50d3455a…`) | **unchanged 2019 file only** (137 features; no 2027/2026 feature names observed) |
| Licensing service / UI | none | `FARO Licensing Service` 2.1.201 (gRPC, .NET 10) + `FARO Licensing Manager` 2.1.201 installed under `ProgramData\FARO Technologies\InTouch` |
| Loose emulator DLL | 2,435,584 B `c0fed84c…` (2019 `kaps` folder, uninstalled) | not present in 2027 install tree or Aladdin runtime; no matching size/SHA in scanned targets |

## 4. Installed HASP / Sentinel binary facts

All facts below are **observed** from `evidence/raw/licence-2027-facts.json`
(parsed PE headers, version resources, export/import tables) unless marked.

| File (location) | Size | SHA-256 | Version / vendor | Exports / imports |
|---|---|---|---|---|
| `LicensingTool\hasp_windows_x64_79264.dll` | 4,795,392 | `621e5fb6c9b241116581a3a2c9feb1027d64549a310a9ca3c80cb7a6d5481198` | 7.90.1.84140, Sentinel LDK, SafeNet, 2019-02-27 | 77 named exports, all; 1 import DLL (`KERNEL32.dll`, 143 functions) |
| `…\Licensing Service\2.1.201\hasp_windows_x64_79264.dll` | 6,501,096 | `cc6cf0af6c0a138bb8074c1404d4c5311680940564da8b3c245e8ec64b6535a4` | 10.31.1.196235, Sentinel LDK, THALES, 2026-07-28 | 79 named exports; `KERNEL32.dll` 138 |
| `…\Licensing Service\2.1.201\hasp_windows_x64_2147484.dll` | 6,501,096 | `76a6369a969fa965fb7953edf3a4fd59c0a47b55c3b73f2192c2bb591e844e43` | 10.31.1.196235, THALES | 79 named exports; KERNEL32 138 |
| `…\Licensing Service\2.1.201\hasp_windows_x64_demo.dll` | 4,812,800 | `eed280fadef2d52a09fd65a82f9f49d9ddd3cf44bf9b0950472caf9c1ea36cfa` | 10.31.1.196236, THALES | 79 named exports; KERNEL32 138 |
| `…\Licensing Service\2.1.201\hasp_windows_demo.dll` | 4,370,432 | `1e1fe55b5e43770f60c190dcb7cfb7fb3965902fb3dc82b79ba1925a400afc86` | 10.31.1.196236, THALES | 79 named exports; KERNEL32 138 |
| `…\Licensing Service\2.1.201\hasp_rt.exe` | 5,720,808 | `adea175b30da22285997515088fef39adbc182fd9a760d3b20a0fd15b4d60d5e` | 32.0.1.196236, "External License Manager", THALES | 0 exports; ADVAPI32 19, USER32 1, KERNEL32 129 |
| `…\Licensing Service\2.1.201\sntl_adminapi_windows_x64.dll` | 399,080 | `cf181f86c875c883f6c5f3c26197daad6aa47171dcd37ffd7829f0e39b11eb73` | 10.3.1.196236, AdminAPI, THALES | 6 exports: `sntl_admin_context_delete`, `sntl_admin_context_new`, `sntl_admin_context_new_scope`, `sntl_admin_free`, `sntl_admin_get`, `sntl_admin_set`; KERNEL32 71 |
| `…\Licensing Service\2.1.201\apidsp_windows_x64.dll` | 296,320 | `81075031a73ac3b21cb2c7bbceb1232f6764ff790d8730734fc31f72e13eb5e6` | 10.3.1.196236, API Dispatcher, THALES | 79 exports (36 named); KERNEL32 75 |
| `LicensingTool\apidsp_windows_x64.dll` | 312,468 | `5df46111c9039603cb99fc650b68bf4ec2385fbb3688f61878ae76f300ecf1e7` | 7.6.1.69948, API Dispatcher, SafeNet, 2017-05-26 | 76 exports (34 named); ADVAPI32 3, KERNEL32 92 |
| `Aladdin Shared\HASP\hasplms.exe` | 14,331,112 | `4ae08fdc62f6c0b11f18d973069d5ad70550fdee7ecb79d086fd4135cc0a4640` | 32.1.1.198361, License Manager, THALES | 0 exports; ADVAPI32 17, WSOCK32 1, USER32 2, VERSION 6, KERNEL32 167 |
| `Aladdin Shared\HASP\hasplmv.exe` | 4,185,832 | `7d297b52cca50ba8e8a262ad3a2e7291929d9b6cbc9987e15b681e6db12e10ed` | 32.1.1.198361, Vendor License Manager, THALES | 0 exports; ADVAPI32 14, KERNEL32 123 |
| `Aladdin Shared\HASP\haspvlib_79264.dll` | 806,632 | `5e6db66348c31c179c522ee695a8fb556e2e4fc3eb3a5a801f72c3e50a186d87` | 10.31.1.196236, Vendor Library, THALES | 3 exports: `vli_get_version`, `vli_init`, `vli_shutdown`; KERNEL32 1 |
| `Aladdin Shared\HASP\haspvlib_2147484.dll` | 727,272 | `76fd3cac5f20521a42343114eedc5c02ad9e7b333ee0be5a4799101859ede76b` | 10.31.1.196236, THALES | 3 exports; KERNEL32 1 |
| `Aladdin Shared\HASP\hasplm.ini` | 1,578 | `95d45a9d82176b1c3a52f85a1c82c8de5add912c06a53048ff1e3e3c91e2bc7a` | version 32.1 1.198361, written 2026-12-22 23:48:50 GMT | text config (see below) |
| `LicensingTool\haspdinst.exe` | 23,076,704 | `435d6281818bf51a…` | 8.13, 2020-08-19 | 0 exports; 4 import DLLs |
| `LicensingTool\FaroRUS.exe` | 16,116,261 | `e0f4c4d0e462c6f8…` | 7.9 (7.9.23583.60000), Sentinel LDK RUS, SafeNet, 2018-11-05 | 0 exports; 13 import DLLs |
| `LicensingTool\hasp_net_windows.dll` | 122,992 | `ee09b5afd8f5d7b6…` | 7.9.22426.60000, managed Sentinel LDK Assembly | managed; imports `mscoree.dll` |

**Ordinal imports:** the facts pass (`ordinal_import_note`) verified that
`hasp_windows_x64_79264.dll` (both copies), `hasp_windows_x64_2147484.dll`,
`hasp_windows_x64_demo.dll`, `hasp_windows_demo.dll`, `haspvlib_*.dll` and
`sntl_adminapi_*_windows*.dll` import only **named** `KERNEL32.dll` functions
— `ordinal_import_count` is **0** for each. The large ordinal counts in
`SCENE.exe` (953) and `iQLib.dll` (704) are MFC/system DLL ordinals
(`mfc140u.dll`, `WS2_32`/`OLEAUT32`/`SHELL32`), **not HASP ordinals**. The 2019
`iQLib.dll` 22-ordinal HASP table therefore has no 2027 counterpart to
reproduce (observed absence of any HASP/Sentinel import in `iQLib.dll`).

**`hasplm.ini` observed values:** `[SERVER] name = kaps_i7`, admin/remote and
logging switches off (`accremote = 0`, `adminremote = 0`, `requestlog = 0`,
`loglocal = 0`, `logremote = 0`, `collect_usage_data = 0`), `accesstoremote = 1`,
`bind_local_only = 0`; `[EMS]` has three URLs: `http://localhost:8080`,
`http://127.0.0.1:8080`, `https://faro.sentinelcloud.com` (the third line has a
UTF-8 BOM before the URL in the file). This file was generated during the
2026-12-22 23:48 UTC install (timestamp in its header).

**`FARO_SCENE_79264_2019.0.0.1457.xml` (vendor catalogue, unchanged):**
vendor id `79264`, vendor name `AZXYA`, 137 features, file mtime 2019-01-18.
Examples (observed): 21075 `SCENE_PROCESS_BASE_2019.0`, 20075
`SCENE_BASE_2019.0`, 21074/20074 `…2018.1`, 21073/20073 `…2018.0`,
21072/20072 `…7.2`, 49002 `RevEng Capture Cronos`, 49001
`RevEng Capture ScanArm`, 40005 `RevEng 2019.0`, 40000 `RevEng 2018.0`,
49999 `RevEng Developer Mode`, 5026/5025/5062/5061/5060 FARO Zone 2018.3
variants. No feature name containing `2027` or `2026` is present (observed).

## 5. FARO licensing components (static profile)

### 5.1 `Faro.Licensing.Standalone.dll` (in-process bridge)

- Native x64 DLL, 177,024 B, PE timestamp 2021-10-06T10:29:12Z, linker 14.28,
  image base `0x180000000`, 6 sections, **109 named exports** in namespace
  `LicensingToolApi` plus `FAROLicensingRPCClient` (e.g. `APIVector<T>`,
  `APIString`, `ApplicationParameters`, `IProduct`, `ITool`, `LicenseProduct`,
  `ProvisionalLicenseInfo`, `PipeClient`, `LogMessage`, `BackgroundEvent`).
- Imports (13 DLLs): `KERNEL32.dll` 27, `MSVCP140.dll` 60, `WINTRUST.dll` 1,
  `VCRUNTIME140.dll` 16, `VCRUNTIME140_1.dll` 1, and UCRT api-set stubs
  (heap/string/runtime/math/convert/locale/stdio/time). **No HASP/Sentinel
  import.**
- Strings (observed): `StdOutRd CreatePipe failed`, `StdInWr CreatePipe failed`,
  `Client is being destroyed and standalone has not exited`,
  `Critical error. Could not launch the Standalone tool`,
  `Could not parse handshake result`, `ProcessId`, `handshake`,
  `Request timed out. Server did not respond in time.`,
  `Server sends garbage`, `HASP SERVICE IS NOT THERE`,
  `FARO.SCENE.LicensingTool.exe`, `LicensingTool\`, `Faro.Licensing.Core.dll`,
  `Faro.Licensing.Sentinel.dll`, `Faro.Licensing.Ux.dll`,
  `hasp_net_windows.dll`, `sntl_adminapi_net_windows.dll`,
  `sntl_adminapi_windows_x64.dll`, `FaroLicToolcloseProduct`,
  `FaroLicToolcloseTool`, `FaroLicToolgetApiVersion`, `FaroLicToolgetTool`.
- Build path leak in its string table:
  `C:\agent\_work\11\s\bin\x64\Release\Faro.Licensing.Standalone.pdb`.
- **Inferred:** this DLL is the thin client that starts the standalone .NET
  licensing tool and exchanges JSON messages over inherited stdio pipes
  (`CreatePipe` / handshake); it is statically imported by `iQLib.dll` and is
  how SCENE reaches Sentinel licensing without importing HASP itself.

### 5.2 `LicensingTool\` (bundled standalone tool and Sentinel runtime)

| File | Size | SHA-256 prefix | Notes (observed) |
|---|---|---|---|
| `FARO.SCENE.LicensingTool.exe` | 80,096 | `a6336d75831157ba` | .NET PE (2 sections, linker 48.0), FileVersion 0.1.0.0, ProductName `FARO SCENE`, Company `FARO Scanner Production GmbH; FARO Technologies`, FileDescription `FARO Licensing`, Comments `FARO Licensing Standalone Tool`; 0 native exports/imports (managed) |
| `Faro.Licensing.Core.dll` | 154,760 | `c9354dc6191a79c4` | .NET, FileVersion 1.4.30.200, ProductName `Faro.Licensing.Ux`, FARO Technologies, imports `mscoree.dll` |
| `Faro.Licensing.Sentinel.dll` | 115,848 | `5aa067feb33d05cf` | .NET, FileVersion 1.4.30.200, ProductName `Faro.Licensing.Ux`, 0 native imports |
| `Faro.Licensing.Ux.dll` | 937,608 | `b9a6ec4aa5817c39` | .NET, FileVersion 1.4.30.200 |
| `hasp_net_windows.dll` | 122,992 | `ee09b5afd8f5d7b6` | .NET, 7.9.22426.60000, Sentinel LDK Assembly |
| `hasp_windows_x64_79264.dll` | 4,795,392 | `621e5fb6c9b24111` | Sentinel LDK 7.90.1.84140, 77 exports |
| `apidsp_windows_x64.dll` | 312,468 | `5df46111c9039603` | Sentinel LDK 7.6.1.69948, 76 exports |
| `haspdinst.exe` | 23,076,704 | `435d6281818bf51a` | Sentinel installer 8.13 |
| `FaroRUS.exe` | 16,116,261 | `e0f4c4d0e462c6f8` | Sentinel LDK RUS 7.9 |
| `FAROLicenseTransfer.pdf` | 392,354 | — | product documentation (PDF, not parsed) |
| `Faro.Presentation.dll` | 6,293,504 | not hashed in facts pass | managed UI/presentation assembly (size observed in folder listing) |
| `sntl_adminapi_net_windows.dll` | 39,456 | not hashed in facts pass | .NET Sentinel AdminAPI wrapper (size observed) |
| `sntl_adminapi_windows_x64.dll` | 129,136 | not hashed in facts pass | older native Sentinel AdminAPI beside the tool (the service ships a 399,080 B 10.3.1 build) |

No `Faro.Licensing.Sentinel.dll` was found in the top-level `Licensing
Manager\2.1.201` directory (facts `missing_targets`); the Manager ships
`FARO Licensing Manager.exe` (228,864 B `ee59c62e…`, 2.1.201.0),
`FARO Licensing Manager.dll` (173,568 B `34fcabbf…`), `Faro.Licensing.UI.dll`
(557,568 B `642a6372…`), `Faro.Licensing.Core.dll` (66,560 B `8b3083a3…`).

### 5.3 `FARO Licensing Service` (`Licensing Service\2.1.201`)

- **`Faro.Licensing.Server.exe`**: 177,664 B, SHA-256 `b0490f4c…`, native x64
  apphost (`is_dotnet_clr: false`), PE timestamp 2026-10-22T12:22:24Z, linker
  14.44, FileVersion 2.1.201.0, ProductName `FARO Licensing Server 2022`,
  Company FARO Technologies, Inc., ProductVersion
  `2.1.201+Branch.master.Sha.2daa516bb1e76856d478f64b2df44ccc7ec717a6`;
  0 exports; 12 imported DLLs (`KERNEL32.dll` 58, `ADVAPI32.dll` 6,
  `SHELL32.dll` 1, `USER32.dll` 1, plus UCRT api-sets).
- Managed DLLs beside it: `Faro.Licensing.Server.dll` 140,800 B `00bcd052…`
  (2.1.200.0, 0 native imports), `Faro.Licensing.Service.Library.dll` 411,136 B
  `84dc7b7d…` (2.1.189.0), `Faro.Licensing.Sentinel.dll` 203,264 B `45ce802d…`
  (2.1.189.0, ProductName `FARO Licensing Sentinel 2022`),
  `Faro.Licensing.Core.dll` 66,560 B `8b3083a3…` (2.1.200.0, byte-identical in
  Manager and Service), plus `Faro.Licensing.Server.deps.json` (49,778 B) and
  `Faro.Licensing.Server.runtimeconfig.json` (617 B).
- `Faro.Licensing.Server.runtimeconfig.json`: `tfm: net10.0`, frameworks
  `Microsoft.NETCore.App 10.0.0` + `Microsoft.AspNetCore.App 10.0.0`,
  `System.GC.Server: true`, BinaryFormatter serialization disabled.
- `appsettings.json`: `UrlManagerLink = https://urlmanager.faro-cloud.com/api/v1`
  (logging default Debug). `appsettings.Development.json`: Grpc logging
  Information.
- `faroCdConfig.json` (2,773 B): declares Licensing Service
  (`ApplicationType: WindowsService`, `ServiceName: licensing.service`,
  `DisplayName: FARO Licensing Service`, prerequisites `AspNetCore_10.0.13`,
  `NETCoreDesk_10.0.13`, `HASPDriverDeploy_1.0.42`) and Licensing Manager
  (`Executable`, shortcut description "Launches the Licensing Manager for FARO
  Creaform and FARO Insight products", related app Licensing Service).
- Managed strings in `Faro.Licensing.Sentinel.dll` / `Service.Library.dll`
  (observed): `Aladdin.HASP`, `hasp_net_standard`, `sntl_adminapi_net_standard`,
  `ApplyV2C`, `AddFingerprintsToLicenseC2V`, `GetLicensesInfoForVendorCode`,
  `TryGetHaspIdFromV2C`, `V2CRecoverFile`, `LicensingAPI`,
  `LicensingServerToAppAPI`, `LicensingAppToServerAPI`, `LoginAllFeaturesAsync`,
  `LogoutAllFeaturesAsync`, `ShowLicenseSelectionWindowAsync`,
  `DetachHaspKeyAsync`, `ReturnHaspKeyAsync`, `TransferHaspKeyAsync`,
  `ActivateLicenseV3Async`, `UpdateLicenseV3Async`, `UrlManagerHelper`,
  `HttpHelper`, `AddGrpc`, `FindLocalDongle`, `SaveLoginFor`,
  `LicensingManagerRequestResult` etc. (strings only; IL not decompiled here).
- Native Sentinel stack beside the service: see §4 (`hasp_windows_x64_79264.dll`
  10.31.1.196235, `hasp_windows_x64_2147484.dll`, demo builds, `hasp_rt.exe`
  32.0.1.196236, `sntl_adminapi_windows_x64.dll` 6 exports, `apidsp` 79
  exports), plus `grpc_csharp_ext.x64.dll` (12,684,056 B), EF Core / SQLite
  (`e_sqlite3.dll`, `Microsoft.EntityFrameworkCore*.dll`), Loggly/Serilog etc.
- InTouch content-addressed store
  (`C:\ProgramData\FARO Technologies\InTouch\Repository`, 256 files,
  268,398,496 B) holds **22 byte-identical copies** of Service/Manager
  DLLs and Sentinel runtime files (e.g. service `Faro.Licensing.Server.dll`
  in `Files/871IjQGfB%2bq9z282dQJjut5bO8w%3d`, service
  `hasp_windows_x64_79264.dll` in `Files/2squcQtmhUc1WJLuSiUV02uWVCQ%3d`).
  The repository is content-addressed; matches do not prove which component
  wrote them (facts limitation).

### 5.4 Endpoints referenced by the licensing components (static)

These literals are observed in the binaries/configs; none were contacted. Full
endpoint tables are in [`update-channel.md`](update-channel.md).

| URL / host | Source (file offset) |
|---|---|
| `https://licensing-activation.faro-cloud.com/` | `Faro.Licensing.Server.dll` offset 103,420 (UTF-16LE) |
| `https://licensing-update.faro-cloud.com/` | `Faro.Licensing.Server.dll` offset 103,510 |
| `https://licensing-activation.dev.faro-cloud.com/` / `…staging…` | `Faro.Licensing.Server.dll` offsets 103,028 / 103,216 |
| `https://licensing-update.dev.faro-cloud.com/` / `…staging…` | `Faro.Licensing.Server.dll` offsets 103,126 / 103,322 |
| `https://urlmanager.faro-cloud.com/api/v1` | `appsettings.json` line 9; `Faro.Licensing.Core.dll` offset 52,579 |
| `http://license.faro.com:6780/flm/` | `FARO.SCENE.LicensingTool.exe` offset 26,467 (UTF-16LE) |
| `https://faro.sentinelcloud.com` (+ `http://localhost:8080`, `http://127.0.0.1:8080`) | `hasplm.ini` lines 58–60, 79 (EMS URLs) |
| `sentinelcustomer.gemalto.com` | `FaroRUS.exe` offset 9,136,216 |
| Loggly consent + auto-update strings (`get_LogglyConsent`, `LogglyConsent`, `Error while running the auto-update:`) | `FARO.SCENE.LicensingTool.exe` offsets 22,928 / 24,356 / 26,583 |

Service-side auto-update symbols (`AutoUpdateService`, `UpdateLicenses`,
`OnCheckTimerElapsed`, `SubscribeToHeartBeatManager`, `LastAutoUpdateDate`,
`AutoUpdatePeriodicity`) are present in `Faro.Licensing.Server.dll` /
`Faro.Licensing.Core.dll` (observed strings), indicating the licensing
service periodically refreshes licence data from the `licensing-update`
hosts (inferred from names; schedule/behaviour not executed).

## 6. Sentinel LDK store, driver packages, services, certificate

- **Sentinel LDK store**: `C:\ProgramData\SafeNet Sentinel\Sentinel LDK`
  exists, **87 files / 2,532 B**, 3 top-level GUID directories
  (`7e5e945a-21ae-fb75-796a-bf51ebbc57b8`, `97a69821-5123-436c-2ca8-96815b50e9e7`,
  `d24bd63d-4380-bb2d-fabf-94109c651a97`), only 3 distinct SHA-256 values
  (mostly 120-byte repeated markers and 0-byte files). `C:\Program Files
  (x86)\Common Files\SafeNet Sentinel` has 43 files / 8,192 B. Store file
  contents were not interpreted (observed inventory only).
- **DriverStore packages** (staged): `akshasp.inf_amd64_50224232b653263d`
  (4 files, 157,146 B), `akshhl.inf_amd64_c0310c7e49015fb9` (4 files,
  361,702 B), `aksusb.inf_amd64_d770553fca0ccaee` (9 files, 939,186 B).
  Registry `HKLM\SOFTWARE\Aladdin Knowledge Systems\HASP\Driver\Installer`:
  Version `10.32.198361.1`, DrvPkgVersion 10.32, infs oem116/117/118; device
  IDs `Aladdin VID0529&PID0001&HaspHL`, `USB\Hasp` (from
  `install-diff-2027.md` / `snapshot-diff-2027.json`).
- **Services after install**: `hasplms` =
  `"C:\Program Files (x86)\Common Files\Aladdin Shared\HASP\hasplms.exe" -run`
  (Automatic, Running); `licensing.service` =
  `"C:\ProgramData\FARO Technologies\InTouch\Applications\Licensing Service\2.1.201\Faro.Licensing.Server.exe"`
  (Automatic, Running); `mosquitto` = `"C:\Program Files\Mosquitto\mosquitto.exe" run`
  (Automatic, Running). No `aks*` kernel service was running in the after
  snapshot.
- **Firewall**: two `Sentinel License Manager` inbound Allow rules (Domain +
  Private; UDP and TCP; local ports `80,1947`), created by the installer.
- **Certificate**: FARO Technologies, Inc. certificate SHA-1
  `CD3CFA6A23F0B7A8418C453750B2844342BCC353`, valid to 2027-05-24 (installed
  under the InTouch bootstrap / `Temp\.net\licensing_installer\…`; see
  `install-diff-2027.md`).
- **2019 loose emulator DLL** (`C:\Users\nitr0\Downloads\HASP AND SCENE
  2019.0.0.1457_kaps\hasp_windows_x64_79264.dll`, 2,435,584 B,
  `c0fed84c…`) is not present in the 2027 install tree, `LicensingTool\`, or
  `Aladdin Shared\HASP`; its size/SHA does not match any parsed 2027 target
  (observed). This doc makes no claim about any 2027 emulator.

## 7. Evidence table

| Fact group | Evidence |
|---|---|
| All 2027 target PE/hash/version/import/export facts, HASP hash comparison, haspvlib verification, Aladdin runtime, Sentinel store, DriverStore, InTouch repository matches, vendor XML features | `evidence/raw/licence-2027-facts.json` (`targets`, `findings`, `vendor_xml`, `sentinel_store`, `driverstore`, `intouch_repository`) |
| SCENE.exe strings / functions / licence gate / build paths | `evidence/raw/zword-scene-2027-inspect.json`, `…-strings-licens.json`, `…-find-strings.json`, `…-sweep.json`; `docs-rea/scene-exe-analysis-2027.md` |
| Files, services, firewall, certificate, registry, HASP/Sentinel install footprint | `evidence/raw/snapshot-diff-2027.json`, `docs-rea/install-diff-2027.md` |
| 2019 baseline hashes / ordinal table / vendor XML | `docs-rea/hasp-dll-comparison.md`, `docs-rea/hasp-emulator-analysis.md`, `docs-rea/scene-exe-analysis-2019.md`, `docs-rea/install-diff-2019.md` |
| Config text values | `…\Licensing Service\2.1.201\appsettings.json`, `appsettings.Development.json`, `faroCdConfig.json`, `Faro.Licensing.Server.runtimeconfig.json`, `Aladdin Shared\HASP\hasplm.ini` (read-only reads; SHAs in `licence-2027-facts.json` targets) |

## Unknowns / next probes

- **Who invokes the FARO Licensing Service vs the standalone tool?** SCENE's
  `iQLib.dll` statically imports `Faro.Licensing.Standalone.dll`, which launches
  `LicensingTool\FARO.SCENE.LicensingTool.exe`; whether SCENE also talks to
  `licensing.service` over gRPC (`LicensingAPI`) is not established. Probe:
  search `iQLib.dll`/`Faro.Licensing.Standalone.dll` strings for gRPC method
  names or host/port, and inspect `faroCdConfig.json` related apps (static only).
- **Which feature IDs the 2027 classic license checks** given the only vendor
  XML is the 2019 file (137 features, no 2027 names). Probe: managed IL
  inspection of `Faro.Licensing.Sentinel.dll` (REA `inspect_managed_members`)
  for feature IDs / vendor code, and strings in `LicensingTool` UI.
- **Sphere XG seat license validation endpoints** and its relation to
  `LicensingToolManager::supportsSceneSeatLicense` (`scene-exe-analysis-2027.md`
  strings); static URLs only so far.
- **HASP runtime selection:** two differently versioned
  `hasp_windows_x64_79264.dll` copies (7.90.1.84140 vs 10.31.1.196235) exist;
  which component loads which, and whether the 7.90 copy is only for the
  standalone tool's installer, needs IL/import-graph confirmation.
- **`hasp_rt.exe` / demo DLL roles** in the service and the meaning of the
  `haspvlib_2147484.dll` vendor id; store contents are opaque markers and not
  interpreted.
- **Signature/hash authenticity** of the Sentinel DLLs was not verified (no
  Authenticode check attempted); known vendor names in version resources are
  observed text, not a trust assertion.
- **Network endpoints** in `appsettings.json`, `hasplm.ini` EMS URLs, the
  licensing service/tool URLs and InTouch repository/catalog are recorded
  statically in [`update-channel.md`](update-channel.md) and
  `evidence/raw/network-strings-2027.json` (never contacted). Remaining
  licensing questions are tracked there (Sentry DSN, `core.api` fragments,
  HTML resource-pack URLs).
- **`FARO.LGU.dll`** is an OpenGL graphics utility (3,868 exports, namespace
  `LGU`), not part of licensing; keep it out of licence-chain conclusions.
