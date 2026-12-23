# Version diff — FARO SCENE 2019.0.0.1457 → 2027.0.1.17980

- Targets:
  - 2019: `C:\Program Files\FARO\SCENE\` (flat; 441 files, 477 entries, 700,511,310 B;
    removed by uninstall before the 2027 install). `SCENE.exe` 9,089,024 B SHA-256
    `a08a51e475adeebebffb59d8ca30c4210ade035a29e3a7eee1650827b26ad849`; `iQLib.dll`
    42,266,624 B SHA-256 `87d23c56fb1de828a8b0a3aa6657ae8e90f4b32c25c8b8ff1fa22170f2c3bd7d`.
  - 2027: `C:\Program Files\FARO\SCENE\2027.0.1.17980\` (versioned; 4,973 files, 5,226
    entries, 8,075,917,032 B). `SCENE.exe` 6,115,200 B SHA-256
    `e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf`; `iQLib.dll`
    27,059,072 B SHA-256 `5b42c667d0690658028ef30dcf152862c76173d3229ff87a9a497c350a427526`.
  - Installers: 2019 `E1846_SCENE_2019.0.0.1457_wManual_x64_Setup.exe` 1,426,622,072 B
    SHA-256 `7AD84BF23A94AB37CFBC37819BE53014BA642EF39D2C65FE15CCD67F75330081`; 2027
    `SCENE_2027.0.1.17980-Offline_Installer.iso` 13,727,154,176 B SHA-256
    `11EC503C26C0D834DFAF8C8F150BAC3DA0D16CD2B3467E984948106C2354FFC2`.
- Date: 2026-12-23.
- Method: static comparison of the 2019 post-install snapshot TSV
  (`scene2019-2019.0.0.1457/after/fs/ProgramFiles.tsv`) with the 2027 post-install TSV
  (`scene-new/after/fs/ProgramFiles.tsv`), cross-checked against live read-only
  `find`/`du` of the 2027 tree; PE/import/export/string facts from
  `evidence/raw/licence-2027-facts.json`, `evidence/rea-2027/`, and
  `evidence/raw/zword-scene-2027-*.json`; 2019 facts from
  [`install-diff-2019.md`](install-diff-2019.md) and
  [`scene-exe-analysis-2019.md`](scene-exe-analysis-2019.md). Nothing executed or
  modified; no network access.
- Evidence: `evidence/raw/snapshot-diff-2019.json`, `evidence/raw/snapshot-diff-2027.json`,
  `evidence/raw/licence-2027-facts.json`, `evidence/rea-2027/`,
  `evidence/raw/zword-scene-2027-inspect.json`,
  `evidence/raw/zword-scene-2027-find-strings.json`,
  `evidence/raw/zword-scene-2027-strings-licens.json`,
  `evidence/raw/zword-scene-2027-sweep.json`; snapshots
  `C:\Users\nitr0\install-snapshots\scene2019-2019.0.0.1457\after\` and
  `C:\Users\nitr0\install-snapshots\scene-new\after\`.
- Confidence: **observed** (path sets, sizes, hashes, PE headers/tables, string literals);
  **derived** (counts, delta arithmetic, comparisons); **inferred** (product intent of
  added/removed modules, runtime use of endpoints).

## 1. Install tree at a glance

| Metric | 2019.0.0.1457 | 2027.0.1.17980 | Delta |
|---|---|---|---|
| Root | `...\FARO\SCENE\` (flat) | `...\FARO\SCENE\2027.0.1.17980\` | versioned subfolder |
| Files / entries | 441 / 477 | 4,973 / 5,226 | +4,532 files / +4,749 entries |
| Total bytes | 700,511,310 | 8,075,917,032 | ×11.5 |
| Top-level files / dirs | 113 / 17 | 154 / 19 | +41 / +2 |
| Relative paths common to both | — | 185 | — |
| Only in 2019 | 292 paths (273 files, 19 dirs) | — | removed |
| Only in 2027 | — | 5,041 paths | added |
| Common files with changed size | — | 109 | — |

Source: `scene2019-2019.0.0.1457/after/fs/ProgramFiles.tsv` and
`scene-new/after/fs/ProgramFiles.tsv` (path/type/size sets, observed). 59 common files
keep the same size. File **hashes** exist for cited files only (2019 snapshot TSVs store
no hashes; live 2019 tree was uninstalled).

## 2. Top-level binaries: size and hash changes

| Binary | 2019 size → 2027 size | 2019 → 2027 note (observed unless marked) |
|---|---|---|
| `SCENE.exe` | 9,089,024 → 6,115,200 | SHA-256 `a08a51e4…b26ad849` → `e8ce4543…2d743cf`; version 7.3.0.1457 → 15.0.1.17980; unsigned → Authenticode signed |
| `iQLib.dll` | 42,266,624 → 27,059,072 | SHA-256 `87d23c56…2c3bd7d` → `5b42c667…a427526`; exports 32,321 → 26,943 |
| `libcef.dll` | 69,842,432 → 285,186,432 | Chromium 2018 build → much newer CEF (plus `chrome_elf.dll`, `chrome_*.pak`, `resources.pak`, `v8_context_snapshot.bin`) |
| `opencv_world300.dll` | 30,045,184 → absent | replaced by `opencv_world4.dll` 83,850,624 + `opencv_sfm4.dll`, `opencv_img_hash4.dll` |
| `Ceres.dll` | 25,777,664 → absent | replaced by `ceres.1.14.0_041.dll` |
| `SFMPlugin.dll` | 11,038,208 → 7,715,200 | |
| `Plugin_API.dll` | 397,312 → 234,880 | |
| `Core_API.dll` | 3,445,248 → 4,876,160 | |
| `WebAPI.dll` | 508,416 → 590,720 | |
| `HttpLib.dll` | 625,152 → 6,206,336 | ×10 growth; HTTP stack now cpprest (`cpprest_2_10.dll`) + `HB.HttpClient.dll` |
| `HandlerLib.dll` | 3,404,288 → 2,748,800 | |
| `MeshLib.dll` | 7,808,000 → 5,700,992 | |
| `ProcessingNode.exe` / `ProcessingNodeService.dll` | 43,520 / 52,736 → 177,024 / 172,416 | |
| `unins000.exe` | 1,217,672 → 4,428,160 | Inno Setup 5.5.9 → 7.1.0 |
| `FaroRUS.exe` | 16,116,261 in root → absent in root | moved to `LicensingTool\FaroRUS.exe` (16,116,261 B, SHA-256 `e0f4c4d0…e43919`) |
| `hasp_windows_x64_79264.dll` | 4,695,040 in root → absent in root | now `LicensingTool\hasp_windows_x64_79264.dll` 4,795,392 B (Sentinel 7.90) + `Licensing Service\2.1.201\...` 6,501,096 B (Sentinel 10.31) |
| `haspdinst.exe` | 17,613,184 in root → absent in root | now `LicensingTool\haspdinst.exe` 23,076,704 B |
| `iQBase.dll` | 555,520 → 349,056 | |
| `iQ3d.dll` | 10,484,736 → 10,899,840 | |
| `Scene_Interfaces.dll` | 2,809,344 → 2,332,984 | |
| `LSLib2.dll` | 3,899,392 → 4,192,128 | |
| `libcef_process.exe` | 530,432 → 686,464 | |
| `E57Plugin.dll` | 315,904 → 514,944 | |
| `geotifflib.dll` | 574,464 → 4,004,736 | |
| `xerces-c_3_1.dll` | 3,021,312 → absent | replaced by `xerces-c_3_3.dll` |
| `tbb.dll` / `tbbmalloc.dll` | 262,456 / 126,776 → absent / 630,144 | replaced by `tbb12.dll` + `tbbmalloc_proxy.dll` |
| `anaconda`/deps: `freetype28.dll`, `glfw3.dll`, `openvr_api.dll`, `vrlib.dll`, `CybSDK.dll` | replaced/upgraded | `freetype.dll`, `glfw3.dll` 83,456 → 244,608, `openvr_api.dll` 304,416 → 823,680, `vrlib.dll` 432,128 → 460,160, `CybSDK.dll` 356,352 → 368,512 |

`HtmlResources\resources.dat` grew 3,228,090 → 8,755,890 B and the localised
`HtmlResources\resources_*.dat` roughly doubled (`-es_MX` dropped, `-pl_PL` dropped);
`HtmlResources\sfmhtmlgui_resources.dat` shrank 6,655,397 → 4,162,740 B (observed
sizes).

## 3. Removed in 2027 (2019-only components)

273 files under 19 directories exist only in 2019 (derived from TSV set difference):

| Removed area | 2019 files | What it was (inferred from file names) |
|---|---|---|
| `DeCapSDK\` + `DeCapSDK.dll`, `DeCapAuthenticator.dll` | 67 | Autodesk ReCap/DeCap photogrammetry SDK, Qt4, OpenCV 2.4/3.1, MKL, LASzip, Xerces-Ad |
| `WebShare\` | 55 | Flash/SWF-based WebShare uploader (`PanoSalado.swf`, `ProjectManager.swf`, `WebScene.swf`, config XML) |
| `OpenNI2\` + `OpenNI2.dll`, `OpenNI.ini` | 14 | depth-camera drivers (Kinect/PS1080/orbbec) |
| `ScannerGUI\` | 7 | Flash scanner GUI (`FlexGUI.swf`, parameter XML) |
| `Manipulators\` | 12 | `.iQMod` manipulator plug-ins |
| `SFM` freestyle/oni/realsense DLLs | 12 | `SFMFreestyle10.dll`, `SFMOni2.dll`, `SFMRealsense.dll`, `SFMVideo.dll`, `SFMDevice.dll` (kept, shrunk), 7 localised `SFMFreestyle10*.dll` |
| Root legacy DLLs | — | `Ceres.dll` (old), `hasp_act_windows_x64.dll`, `hasp_windows_x64_79264.dll`, `haspdinst.exe`, `FTF.dll`, `ForensicPlugin.dll`, `LSCamCal.dll`, `LicenseTransfer.pdf`, `LogLib.dll`, `MACAddressFillerPlugin.dll`, `MorfCtrl.dll`, `PODWriter64.dll`, `PThreadVC2.dll`, `ScannerCompensation.dll`, `Scanner_API.dll`, `cg.dll`, `cgGL.dll`, `cp211_vrml1to2.dll`, `cpelib.dll`, `d3dcompiler_43.dll`, `devtools_resources.pak`, old CEF `.pak`/`natives_blob.bin`/`snapshot_blob.bin`, `iQOpen.dll`, `openNI`, `vrml1tovrml2.exe`, `ueye_api_64.dll`, `realsense.dll`, old `Apps\Orthographic Photo Generator\` (10 DLLs) |

2019 top-level plugins: `E57Plugin.dll`, `ForensicPlugin.dll`,
`MACAddressFillerPlugin.dll`, `PTZPlugin.dll`, `Plugin_API.dll`, `SFMPlugin.dll`
(6). 2027 keeps `E57Plugin.dll`, `PTZPlugin.dll`, `Plugin_API.dll`, `SFMPlugin.dll`
and adds 11 top-level plugins (below).

## 4. Added in 2027 (2019-absent components)

5,041 new relative paths (observed). Files per new/expanded top directory:
`Apps` 4,151 (2019: 21), `locales` 220 (2019: 10), `Languages` 189 (2019: 56),
`els-sdk` 58, `LicensingTool` 44, `aiserver` 34, `Autodesk` 26, `Visualizers` 18,
`crashhandler` 12, `AssetPlugin` 1.

- **AI stack:** `aiserver\` (5.93 GB: CUDA 12, cuDNN 9, TensorRT 10, ONNX Runtime CUDA,
  `ailib.dll` 144,956,288 B, `aiserver.exe` 5,804,928 B), plus models under
  `C:\Program Files\Common Files\FARO\SCENE\AI\ai-v1\models\` (15 files,
  7,873,413,869 B: `Sam3`, `gemma-4-E2B`, `RealESRGAN_x2plus/x4plus.onnx`) —
  2027 install also adds `noise_classifier.lut.bin` 100,000,008 B.
- **Licensing:** `LicensingTool\` (44 files: `FARO.SCENE.LicensingTool.exe`,
  `hasp_windows_x64_79264.dll` 7.90, `haspdinst.exe`, `hasp_net_windows.dll`,
  `apidsp_windows_x64.dll`, `Faro.Licensing.{Core,Sentinel,Ux}.dll`,
  `FAROLicenseTransfer.pdf`); core-side `Faro.Licensing.Standalone.dll` (177,024 B),
  `FARO.LGU.dll` (444,800 B), `FARO.RLY.3.4.0.dll` (6,207,360 B), `FARO.CPE.1.2.3.dll`.
  Separate `licensing.service` (`Faro.Licensing.Server.exe`) and `mosquitto` broker
  live outside the install tree (`ProgramData\FARO Technologies`,
  `C:\Program Files\Mosquitto`); see [`licence-chain-2027.md`](licence-chain-2027.md)
  and [`install-diff-2027.md`](install-diff-2027.md).
- **New SDK / algorithm DLLs (top-level, 95 new top-level files total):**
  `FLS.*` (16: `Algorithms`, `DataStructures`, `ELSLib`, `GeoslamLib`, `SceneScanLib`,
  `StandAloneImpl`, …), `FL.*` (5: FocusScan), `FC.*` (3), `FDC.*` (3),
  `HB.*` (8: HoloBuilder auth/http/tree-merge), `Swift.MobileScanning*` (3),
  `PhotoCore.{Coloring,ComputeEngine}.dll`, `PointCloudSelectionLib.dll`, `PoseGraph.dll`,
  `RegistrationPoseGraph*.dll`, `Focus*.dll`, `Geoslam*.dll`, `RoviScandata.dll`,
  `SFMDb.dll`, `SFMHandlerLib.dll`, `AnalyticsLib.dll`, `LASlib.dll`, `tiff.dll`,
  `exif-12.dll`, `ceres.1.14.0_041.dll`, `mimalloc*.dll`, `cpprest_2_10.dll`,
  `openpgp_utils.dll`, `vl.dll`, `SEMA_SpwConverter.dll`, `E57Format.dll`,
  `LibFaroPsuDriver.dll`, `ScannerCompensationSceneIntegration.dll`, `ServiceLib.dll`,
  `Logging.dll`, `HoloBuilderCompatibility.dll`.
- **New top-level plugins (11):** `AssetPlugin.dll`, `ELSPlugin.dll`,
  `ELS_OnSiteCompPlugin.dll`, `FLSPointSetPlugin.dll`, `FQCPlugin.dll`,
  `HoloBuilderPlugin.dll`, `MobileScanningPlugin.dll`, `RealitySolutionsPlugin.dll`,
  `ScanOptimizationByRegistrationPlugin.dll`,
  `ScanOptimizationByRegistrationUIPlugin.dll`, `SceneScanPlugin.dll`.
- **Apps:** 2019 had only `Apps\Orthographic Photo Generator` (21 files). 2027 has
  `Apps\{AreaMeasurement, Orthophoto, QualityManager, SCENE_2go, UniformFilter,
  VideoPro, VolumeMeasurement}` with 4,151 files; `Orthophoto` moved/renamed, and
  `SCENE_2go` alone is ~501 MB (observed `du`).
- **Other new dirs:** `els-sdk\` (58 files, 140,728,064 B), `Autodesk\` (26 files,
  26,482,048 B), `Visualizers\` (18 files), `crashhandler\` (12 files: crash reporter),
  plus 13 new localised language DLL sets (`Languages` gained `*KOR.dll`/`*VIT.dll`
  variants).
- **CEF / Chromium:** `libcef.dll` 285 MB, `chrome_elf.dll`, `chrome_100_percent.pak`,
  `chrome_200_percent.pak`, `resources.pak`, `v8_context_snapshot.bin`, `icudtl.dat`
  10,206,624 → 10,876,560, all `locales\*.pak` ~20–25× larger (observed sizes).

## 5. Import / export changes

### `SCENE.exe`

| Table | 2019 | 2027 | Evidence |
|---|---|---|---|
| Import DLLs | 36 static + 2 delay-load | 39 static + 1 delay-load | (`scene-exe-analysis-2019.md`; `evidence/rea-2027/scene-exe-inspect-pe-imports.json`, ev_d6f89910…) |
| Import count | 4,514 | 4,339 standard + 17 delay | same |
| `iQLib.dll` | 1,892 | 1,769 | `licence-2027-facts.json` |
| `mfc140u.dll` | 1,022 | 953 | same |
| `iQ3d.dll` | 715 | 759 | same |
| `MSVCP140.dll` | 197 | 180 | same |
| `LSBase.dll` | 149 | 126 | same |
| `USER32.dll` / `KERNEL32.dll` | 94 / 91 | 113 / 92 | same |
| `iQBase.dll` | 54 | 68 | same |
| `Core.dll` | 38 | 14 | same |
| Delay-load | `Scene_Interfaces.dll` 17, `DeCapSDK.dll` 3 | `Scene_Interfaces.dll` 17; **`DeCapSDK.dll` gone** | same |
| New DLL imports | — | `mimalloc.dll` 9, `opencv_world4.dll` 13, `Logging.dll` 15, `LSLib2.dll` 15, `HttpLib.dll` 5, `WebAPI.dll` 5, `ServiceLib.dll` 3, `SceneScanPlugin.dll` 13, `MeshLib.dll` 1, `dwmapi.dll` 1, `Scene_Interfaces.dll` static? (delay only) | same |
| `libcef.dll` imports | present | 30 | same |
| Export table | **none** | **537 named exports**, DLL name `iQScene.exe` | `evidence/rea-2027/scene-exe-inspect-native-exports.json` (summary ev_76036e68…, parent ev_02c31446…) |

### `iQLib.dll`

| Table | 2019 | 2027 | Evidence |
|---|---|---|---|
| Size / SHA-256 | 42,266,624 B / `87d23c56…2c3bd7d` | 27,059,072 B / `5b42c667…a427526` | `install-report.md`; `licence-2027-facts.json` |
| Exports | 32,321 | 26,943 (export directory RVA 0x1509bd0, DLL name `iQLib.dll`) | `evidence/rea-2027/iqlib-inspect-native-exports.json` (summary ev_0af8dfb3…, parent ev_d18d7aaa…) |
| Import DLLs | includes `hasp_windows_x64_79264.dll` (22 ordinals) | 53 DLLs; **zero HASP/Sentinel DLL imports** | `scene-exe-analysis-2019.md`; `licence-2027-facts.json` (`scene_exe_and_iqlib_hasp_import_analysis`) |
| Ordinal imports | 22 HASP ordinals | 704 ordinals, all `WS2_32.dll`/`OLEAUT32.dll`/`SHELL32.dll`/`mfc140u.dll` — **no HASP ordinals** | `licence-2027-facts.json` (`ordinal_import_note`) |
| New licensing dependency | — | `Faro.Licensing.Standalone.dll` (22 C++ `LicensingToolApi` imports) | `licence-2027-facts.json` (`licensing_link_observed`) |
| Other new imports | — | `FARO.RLY.3.4.0.dll`, `FARO.CPE.1.2.3.dll`, `opencv_world4.dll`, `tbb12.dll`, `exif-12.dll`, `LASlib.dll`, `xerces-c_3_3.dll`, `GeotiffLib.dll`, `PointCloudSelectionLib.dll`, `Faro.Licensing.Standalone.dll`; dropped `hasp_windows_x64_79264.dll`, `xerces-c_3_1.dll`, `opencv_world300.dll`, `tbb.dll` | same |

`librarian note`: the large 953 (`SCENE.exe`) / 704 (`iQLib.dll`) ordinal counts are
MFC `mfc140u.dll` and Winsock/COM ordinals, not HASP (observed `ordinal_imports` in
`licence-2027-facts.json`). Full HASP DLL export/ordinal tables are in
[`licence-chain-2027.md`](licence-chain-2027.md) and
[`hasp-dll-comparison.md`](hasp-dll-comparison.md).

## 6. Hardening, resources and strings

| Property | 2019 | 2027 | Evidence |
|---|---|---|---|
| Sections | 10 (`.idata`, `.didat`, `.gfids`, `.tls`, `.00cfg` present) | 7 (`.text`, `.rdata`, `.data`, `.pdata`, `_RDATA`, `.rsrc`, `.reloc`) | `scene-exe-analysis-2019.md`; `scene-exe-analysis-2027.md` |
| ASLR (`DYNAMIC_BASE`) | off | **on** | REA `inspect_binary_hardening` |
| CFG | DllCharacteristics bit on, `.gfids`/`.00cfg` sections present | bit **off**; `GuardFlags=0x100` only, CFG table null/0 | REA load-config |
| Authenticode | none | present: 12,160 B PKCS#7, signer `CN=FARO Technologies, Inc.` (serial `0141aad5…`), valid 2026-06-24 → 2027-05-23, DigiCert chain | `evidence/rea-2027/scene-exe-inspect-pe-certificates.json` (ev_3ea45427…) |
| Overlay | none | 12,160 B = certificate table only | REA `inspect_pe_overlay` (ev_9efbd12e…) |
| Debug directory | not recorded | CodeView RSDS; PDB `C:\Dev\BuildAgent\work\87ba3ea94c3eb191\ScanSoftware\Release.x64\iQScene.pdb` (GUID 4D16C448-…, age 1); no PDB shipped | Zword `inspect` (`evidence/raw/zword-scene-2027-inspect.json`) |
| Resources | 454 resources / 461 dirs, 16 named types incl. `REGISTRY`/`TYPELIB` | 445 resources / 462 dirs; RT_STRING 94 → 103, RT_ICON 118 → 108, RT_MENU 69 → 63, RT_DIALOG 57 → 56, RT_BITMAP 37 → 32; named `REGISTRY`/`TYPELIB` rows no longer reported | REA `inspect_pe_resources` (ev_af2cdcf1…) |
| Strings | 23,520 | 52,687 (47,071 ASCII, 2,721 UTF-8, 2,895 UTF-16LE) | Zword `inspect` / `strings` |
| Licence strings | `ID_LICENSE_MANAGER`, `ID_PRODUCT_ACTIVATION`, `IDS_HASP_LM_*`, `IDS_INFO_LICENSE_EXPIRED/TIME` | `ID_LICENSE_MANAGER`/`ID_PRODUCT_ACTIVATION` remain in `.rsrc` XML; adds `iQ::startupLicenseGate`, `-forceSceneSeatLicense`, Sphere XG seat-license messages, `iQ::LicensingToolManager`, `iQ::iQLicenseManager`, `iQ::StartupLicenseGate` | `scene-exe-analysis-2027.md`; `zword-scene-2027-find-strings.json` |
| Update / network strings | not assessed in 2019 | `https://farosoftwareupdate.websharecloud.com/scene/newVersions.json`, `…/scene/sendUsageData.json`, `https://help.holobuilder.com/...`; see [`update-channel.md`](update-channel.md) | Zword find-strings, `evidence/raw/network-strings-2027.json` |

## 7. Licensing chain diff (summary)

| Aspect | 2019 | 2027 | Evidence |
|---|---|---|---|
| Classic HASP binding | `iQLib.dll` statically imports 22 HASP ordinals from `hasp_windows_x64_79264.dll` in install root | none in `SCENE.exe`/`iQLib.dll`; `iQLib` → `Faro.Licensing.Standalone.dll`; separate `Faro.Licensing.Server.exe` service | `scene-exe-analysis-2019.md`; `licence-2027-facts.json`; [`licence-chain-2027.md`](licence-chain-2027.md) |
| Installed HASP runtime | `haspvlib_79264.dll` 760,832 B SHA-256 `55a11f81…9f927` (vendor library 7.60.x) | 806,632 B SHA-256 `5e6db663…186d87` (FileVersion 10.31.1.196236, THALES); adds `haspvlib_2147484.dll` 727,272 B, `hasplms.exe` 14,331,112 B, `hasplmv.exe` 4,185,832 B, help/templates | `install-diff-2019.md`; `licence-2027-facts.json` |
| `haspdinst.exe` | 7.90 (17,613,184 B) | 10.32 (23,076,704 B SHA-256 `435d6281…c1918`); actual install via InTouch `HASPDriverDeploy` | `licence-2027-facts.json`; `install-diff-2027.md` §7 |
| Driver / service | `haspdinst` 7.90 failed (`hasplms` not registered, error 1060); no kernel driver | `hasplms` RUNNING, 3 DriverStore packages (`akshasp`/`akshhl`/`aksusb`), firewall rule TCP+UDP 80,1947, driver Version 10.32.198361.1 | `install-diff-2027.md` §6–7 |
| Vendor XML | `FARO_SCENE_79264_2019.0.0.1457.xml` 21,565 B, vendor 79264/AZXYA | **unchanged** (same 21,565 B SHA-256 `50d3455a…a698d`, mtime 2019-01-18), 137 features / 166 products | `licence-2027-facts.json` (`vendor_xml`) |
| HASP API DLL copies | one `hasp_windows_x64_79264.dll` 4,695,040 B (genuine 7.60.1.70448) | `LicensingTool` copy 4,795,392 B (7.90.1.84140, SafeNet) + InTouch Licensing Service copy 6,501,096 B (10.31.1.196235, THALES); plus demo/2147484/sntl_admin DLLs | `licence-2027-facts.json` (`hasp_windows_x64_79264_hash_comparison`) |
| Sentinel store | 1 container (`d24bd63d-…`, 29 files) | 3 containers (+`7e5e945a-…`, `97a69821-…`; 87 files, 2,532 B) + Common Files Sentinel LDK storage | `install-diff-2027.md` §7; `licence-2027-facts.json` |
| Loose emulator DLL | `hasp_windows_x64_79264.dll` 2,435,584 B SHA-256 `C0FED84C…DC99` (downloaded, never installed) | no comparable loose emulator observed in the 2027 install; LicensingTool ships genuine Sentinel binaries | `hasp-dll-comparison.md`; `licence-2027-facts.json` |

## 8. `zword diff` highlights — not run (limitation)

**Blocker:** `zword diff` requires both `SCENE.exe` and `iQLib.dll` builds. The 2019
install was uninstalled before the 2027 install; the `C:\Program Files\FARO\SCENE\`
files are gone from disk and the snapshot TSVs store only path/size/mtime, not bytes.
The 2019 installer (`E1846_SCENE_2019.0.0.1457_wManual_x64_Setup.exe`, 1,426,622,072 B
SHA-256 `7AD84BF2…30081`) remains in
`C:\Users\nitr0\Downloads\HASP AND SCENE 2019.0.0.1457_kaps\`, but no safe static
Inno-Setup extractor (`innoextract`) is installed and installing a tool / running the
installer is outside the constraints. Therefore **no `zword diff` output exists** for
this pass; the comparison above is derived from the 2019 documentation + 2027
evidence, and the binary-level diff is carried as an unknown below.

What is available from Zword 0.2.3 on the 2027 build (for a future diff baseline):
`evidence/raw/zword-scene-2027-inspect.json` (7 sections, entry 0x140249cf8, PDB),
`zword-scene-2027-sweep.json` (14,043 candidates, 12,979 complete, 1,064 partial,
8.8 s, 8 workers), `zword-scene-2027-find-strings.json` and
`zword-scene-2027-strings-licens.json` (73 licence strings, binary id
`e8ce4543…d743cf`), plus `evidence/rea-2027/zword-iqlib-inspect.json` for
`iQLib.dll` (21 segments; binary id `5b42c667…a427526`).

## Unknowns / next probes

- **Run `zword diff` once a 2019 copy is available:** statically extract the 2019
  `SCENE.exe`/`iQLib.dll` from the installer with a vetted Inno Setup extractor (or a
  user-provided copy) into `extracted/2019/`, verify SHA-256 `a08a51e4…b26ad849` and
  `87d23c56…2c3bd7d`, then run
  `zword diff <2019/SCENE.exe> "<2027>/SCENE.exe"` and the same for `iQLib.dll`.
  Do **not** execute either binary.
- File-level hashes for the 185 common paths are not in the snapshots (only sizes):
  compute SHA-256 of the 2027 copies and re-hash a 2019 copy if extracted to confirm
  which of the 109 size-changed files are byte-changed vs identical.
- The 2019 resource-type list included `REGISTRY`/`TYPELIB`; the 2027 summary shows
  only custom numeric types 240/241 — confirm whether those types moved or were removed
  by inspecting full resource rows.
- Purpose of the 537 new `SCENE.exe` exports (DLL name `iQScene.exe`) and of the
  removed `DeCapSDK`/`WebShare`/OpenNI2/Flash scanner GUI modules: check how 2027
  replaces WebShare/DeCap (new `HoloBuilderPlugin`, `RealitySolutionsPlugin`,
  `AppInstaller.exe` vs removed Flash assets) — inferred only from names/sizes so far.
- `iQLib.dll` export count 32,321 → 26,943: not yet classified (renamed/dropped
  C++ exports); an export-name diff needs a 2019 export dump.
