# FARO SCENE — install report

Static-analysis workspace summary for the FARO SCENE installs covered by this
repository. Action log: [`changelog.md`](changelog.md). Environment and status
checklist: [`notes.md`](notes.md). Deep-dives: [`docs-rea/`](docs-rea/README.md).

| Version | Installer | Install location | Status |
|---|---|---|---|
| `2019.0.0.1457` (app `7.3.0.1457`) | `E1846_SCENE_2019.0.0.1457_wManual_x64_Setup.exe` — 1,426,622,072 B, SHA-256 `7AD84BF23A94AB37CFBC37819BE53014BA642EF39D2C65FE15CCD67F75330081` | `C:\Program Files\FARO\SCENE\` (flat) | analysed 2026-12-22; uninstalled 2026-12-22 |
| `2027.0.1.17980` | `SCENE_2027.0.1.17980-Offline_Installer.iso` — 13,727,154,176 B, SHA-256 `11EC503C26C0D834DFAF8C8F150BAC3DA0D16CD2B3467E984948106C2354FFC2` | `C:\Program Files\FARO\SCENE\2027.0.1.17980\` (versioned subfolder) | installed 2026-12-22 ~23:46 UTC; post-install snapshot 2026-12-22T23:56:41Z; static analysis complete; tree kept after the 2027.0.2 upgrade |
| `2027.0.2.18133` | `SCENE_Installer_Release.exe` (online stub, Inno 7.0.0.3) — 2,200,160 B, SHA-256 `D9732A189C90489164EF071807D115D01EC4AD2B7B924FE607839C462C8B0768`; payload `SCENE_2027.0.2.18133_Setup_Online.tmp` (Inno 7.1.0) downloaded and deleted by the stub | `C:\Program Files\FARO\SCENE\2027.0.2.18133\` (versioned subfolder) | installed 2026-12-26 ~17:53 UTC; before/after snapshot 17:31:19Z / 17:54:14Z (`scene-2027.0.2.18133`); install diff done; patchers checked (both refuse — rework pending) |

---

## 2019.0.0.1457 — baseline install

Date of analysis: 2026-12-22. Source: `C:\Program Files\FARO\SCENE\` (installed
by the user from the `HASP AND SCENE 2019.0.0.1457_kaps` download folder; later
uninstalled before the 2027 install). Method: two full machine snapshots
(`tools/snapshot.ps1`) + REA static pe parsers/resource/string inspection + Python
PE cross-checks; nothing executed.

### 1. Install facts

| Fact | Value |
|---|---|
| Install location | `C:\Program Files\FARO\SCENE\` (441 files, 130 top-level entries) |
| Display name | `SCENE 2019.0.0.1457 x64` (FARO Scanner Production GmbH) |
| App version | `7.3.0.1457` (internal product `SCENE7`) |
| Installer | Inno Setup 5.5.9; uninstall key `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\{5DEAF875-4891-4798-A931-C6F04FB4E019}_is1` |
| Companion installs | `FARO LS 1.1.703.0 (64bit)` (MSI `{01A0A63E-E622-47B3-BAE2-F7987112DDAB}`), `SCENE Redistributable Package 2.0.19.1457 (64bit)` (`{FE9849E5-9882-4161-86CE-A0BE509601C3}`) |
| Programs registered | 12 new entries in `installed_apps.tsv` (SCENE, FARO LS, redistributable + VC++ 2005–2013 x64 runtimes) |
| Disk cost | free C: 395,985,850,368 → 394,092,244,992 B (**1,893,605,376 B ≈ 1.76 GiB**) |
| Root digest (REA inventory) | not captured in 2019 pass |
| Services / drivers | **none installed** — `System32\drivers` diff 0, `DriverStore` diff 0; `aksdrvsetup.log`: `Unable to start hasplms service … Windows error 1060` |
| Scheduled tasks / firewall / certificates / environment | no FARO/HASP entries |
| User data | `HKCU\Software\FARO\*` (25 keys: `SCENE`, `SCENE7\Settings`, `Installations\C:/Program Files/FARO/SCENE/`), `C:\Users\nitr0\AppData\Local\FARO\SCENE\Data`, `%TEMP%\SCENEUsageData\*.log` |
| Vendor HASP files | `C:\Program Files (x86)\Common Files\Aladdin Shared\HASP\haspvlib_79264.dll` (760,832 B, SHA-256 `55a11f8161bad49de4796e6b5099b61e2a98080acc609c98b0140e6b4189f927`), `vendors\FARO_SCENE_79264_2019.0.0.1457.xml` (21,565 B, vendor code `79264`) |
| Sentinel store | `C:\ProgramData\SafeNet Sentinel\Sentinel LDK\d24bd63d-4380-bb2d-fabf-94109c651a97\` (29 obfuscated files) |
| Uninstall residue | `C:\ProgramData\FARO\SCENE`, `C:\Users\nitr0\AppData\Local\FARO\SCENE`, `C:\Windows\aksdrvsetup.log`, vendor HASP folder, Sentinel LDK store, two MSI entries (`FARO LS`, `SCENE Redistributable Package`) |

Detailed evidence: [`docs-rea/install-diff-2019.md`](docs-rea/install-diff-2019.md).

### 2. What the application is

FARO SCENE is a 3-D laser-scan registration / cleaning desktop application: an
MFC 14 (`mfc140u.dll`) x64 shell using FARO's `iQ*` framework (`iQLib.dll`,
`iQ3d.dll`, `iQBase.dll`, `LSBase.dll`, `Core.dll`, `LSLib2.dll`, `MeshLib.dll`,
`SFMPlugin.dll`, ...) with an embedded Chromium (`libcef.dll` ~70 MB),
OpenCV 3 (`opencv_world300.dll` ~30 MB) and Ceres (`Ceres.dll` ~25.8 MB).

Main binaries observed in 2019:

| File | Size | Notes |
|---|---|---|
| `SCENE.exe` | 9,089,024 B | main MFC/CEF GUI; SHA-256 `a08a51e475adeebebffb59d8ca30c4210ade035a29e3a7eee1650827b26ad849`; version `7.3.0.1457-0` / product `2019.0.0.1457`; unsigned |
| `iQLib.dll` | 42,266,624 B | FARO core + licensing engine; SHA-256 `87d23c56fb1de828a8b0a3aa6657ae8e90f4b32c25c8b8ff1fa22170f2c3bd7d`; 32,321 exports |
| `hasp_windows_x64_79264.dll` | 4,695,040 B | **genuine** SafeNet HASP runtime (`7.60.1.70448`); SHA-256 `B5465B128FCAFABE66BEB41D31CF0B1EA064C80104A3D1F06220392A939B51A4`; 77 exports → 77 distinct RVAs, 142 KERNEL32 imports |
| `libcef.dll` | ~69.8 MB | embedded Chromium |
| `opencv_world300.dll`, `Ceres.dll` | ~30 MB, ~25.8 MB | computer vision / bundle adjustment |
| `haspdinst.exe` | 17.6 MB | SafeNet HASP installer helper (ran during install) |
| `FaroRUS.exe` | 16.1 MB | FARO Remote Update / Registration tool (second HASP client) |
| `SFMPlugin.dll`, `iQ3d.dll`, `MeshLib.dll`, `SFMFreestyle10.dll`, `LSLib2.dll`, `ScannerCompensation.dll`, `Core_API.dll`, `HandlerLib.dll`, `Scene_Interfaces.dll`, `xerces-c_3_1.dll`, `ueye_api_64.dll`, ... | | plugins / scan & UI libraries |

Downloaded-but-not-installed (in `…_kaps` folder):
`hasp_windows_x64_79264.dll` — 2,435,584 B, SHA-256
`C0FED84CDFF3621B36C0C69C5DCF07B1C0ABD74C36D4720AAAFF15349E92DC99` — a **HASP
key emulator** (77 export names → 7 stubs, VM/packer sections, 2 imports, no
version info, NX off). See [`docs-rea/hasp-dll-comparison.md`](docs-rea/hasp-dll-comparison.md)
and [`docs-rea/hasp-emulator-analysis.md`](docs-rea/hasp-emulator-analysis.md).

### 3. Hardening / release-hygiene observations (2019)

From REA `inspect_binary_hardening` / PE parse of `SCENE.exe` (PE32+ x86-64,
image base `0x140000000`):

| Property | State |
|---|---|
| ASLR (`dynamic_base`) | **off** (DYNAMIC_BASE clear) |
| `high_entropy_va`, `nx_compat` | **on** |
| `guard_cf` (CFG flag) | on (per PE DllCharacteristics) |
| Authenticode signature | **none** (security directory 0) |
| Overlay | none (image end == file end) |
| Resources | 454 resources / 461 directory entries: 18 icon groups, 118 icons, 14 cursors, 37 bitmaps, 69 menus, 57 dialogs, 94 string tables, 1 manifest, 1 version, plus METADATA/REGISTRY/TYPELIB/TRANSLATION/AFX_DIALOG_LAYOUT |
| Imports | 4,514 imports from 36 DLLs (`iQLib.dll` 1,892, `mfc140u.dll` 1,022, `iQ3d.dll` 715, `MSVCP140.dll` 197, `LSBase.dll` 149, `USER32.dll` 94, `KERNEL32.dll` 91, ...) + 2 delay-load DLLs (`Scene_Interfaces.dll` 17, `DeCapSDK.dll` 3) |
| Strings | 23,520 strings incl. `ID_LICENSE_MANAGER`, `ID_PRODUCT_ACTIVATION`, `IDS_HASP_LM_*`, `IDS_INFO_LICENSE_EXPIRED/TIME`; XML `<grant object="LicenseManager:Create"/>`, `ProductActivation:Create` |

Release-exposure audit (`audit_release_exposure`) was **not run** in the 2019
pass (installed binary is now gone; the 2027 pass will run it).

### 4. Licensing state (2019)

```
SCENE.exe ──(1,892 imports incl. HASP / HASPLicenseManager / DlgLicenseManager)──▶ iQLib.dll
iQLib.dll ──(22 HASP ordinals)──▶ hasp_windows_x64_79264.dll (genuine runtime in install)
                                 └─ or the downloaded emulator DLL if swapped in
```

- `haspdinst` 7.90 failed: `hasplms` service not registered (Windows error 1060),
  bundled provisional `SCENE_2019_0_Provisional_30_days.v2c` failed with error 33,
  `failed register ems url`.
- No kernel driver (`aksdf.sys`, `hardlock.sys`, `haspflt.sys`, ...) present after
  install — verified by snapshot diff and `vendor_paths_probe.txt`.
- Vendor XML features include `20075 SCENE_BASE_2019.0`, `21075 SCENE_PROCESS_BASE_2019.0`,
  2018.x/7.2 variants, `49999 RevEng Developer Mode`, `40005 RevEng 2019.0`, Zone
  5025/5060/5061/5062, etc.
- End-to-end chain detail: [`docs-rea/scene-exe-analysis-2019.md`](docs-rea/scene-exe-analysis-2019.md).

### 5. Networking hints (2019)

Not assessed in the 2019 pass (no URL/endpoint mining of `iQLib.dll`,
`FaroRUS.exe`, `libcef.dll` or strings was done). Pending workstream for 2027.

### 6. Evidence files / locations (2019)

| Location | What it is |
|---|---|
| `C:\Users\nitr0\install-snapshots\scene2019-2019.0.0.1457\{before,after}\` | full machine snapshots (fs/sys/reg/vendor probe/metadata) |
| `C:\Users\nitr0\install-snapshots\after-snapshot.log` | 2019 `after` snapshot log |
| `C:\Users\nitr0\install-snapshots\before-new-snapshot.log` | 2027 pre-install baseline snapshot log |
| `C:\Users\nitr0\Downloads\HASP AND SCENE 2019.0.0.1457_kaps\` | installer (emulator DLL was present earlier in session; absent from folder at 23:48 UTC) |
| `evidence/raw/snapshot-diff-2019.json`, `evidence/raw/snapshot-diff-2027.json` | `tools/snapshot_diff.py` output for the 2019 and 2027 snapshot pairs |
| `docs-rea/hasp-emulator-analysis.md` | REA evidence IDs for the static DLL analysis (some prefixes only; registry was reset on session close) |

---

## 2027.0.1.17980 — install facts and analysis

Recorded 2026-12-22 23:41–23:56 UTC. Detailed diff:
[`docs-rea/install-diff-2027.md`](docs-rea/install-diff-2027.md).

| Fact | Value |
|---|---|
| Installer | `C:\Users\nitr0\Downloads\SCENE_2027.0.1.17980-Offline_Installer.iso` — 13,727,154,176 B, SHA-256 `11EC503C26C0D834DFAF8C8F150BAC3DA0D16CD2B3467E984948106C2354FFC2` |
| Install target | `C:\Program Files\FARO\SCENE\2027.0.1.17980\` — 4,973 files, 254 dirs, 8,075,917,032 B (versioned subfolder; 2019 was flat) |
| Pre-install baseline | `C:\Users\nitr0\install-snapshots\scene-new\before\` — 46 files, 52.5 s, started 2026-12-22T22:43:55Z, free C: 390,957,862,912 B |
| Post-install snapshot | `\scene-new\after\` — started 2026-12-22T23:56:41Z, 76.8 s, 46 files, free C: 359,309,668,352 B; log `after-new-snapshot.log` |
| Free-space delta | −31,648,194,560 B (−29.47 GiB); includes the 13.73 GB ISO downloaded between snapshots (mtime 22:55 UTC) |
| Installed programs delta | +33 / −4 (`installed_apps.tsv`): SCENE 2027.0.1.17980 x64, SCENE Redistributable Package 2.1.9.17980, Licensing Manager 2.1.201, Licensing Service 2.1.201, Eclipse Mosquitto 2.1.2, .NET 6/8/10 runtimes + ASP.NET Core 10, VC++ 2010/2022 refresh |
| New trees | `Program Files\Common Files\FARO` AI models 7,873,413,869 B; `Program Files\dotnet`; `Program Files\Mosquitto`; `ProgramData\FARO Technologies\InTouch` (Licensing Manager/Service, 620 files, 268,547,270 B); `ProgramData\FARO\Freestyle\customize` |
| Services | `hasplms` (Automatic, Running), `licensing.service` / `Faro.Licensing.Server.exe` (Automatic, Running), `mosquitto` (Automatic, Running) |
| Drivers staged | DriverStore `akshasp.inf_amd64_50224232b653263d`, `akshhl.inf_amd64_c0310c7e49015fb9`, `aksusb.inf_amd64_d770553fca0ccaee`; HASP driver installer registry Version 10.32.198361.1 |
| Firewall / cert | Inbound rule `Sentinel License Manager` TCP+UDP local ports 80,1947 (Domain, Private); new cert `CN=FARO Technologies, Inc.` SHA-1 `CD3CFA6A23F0B7A8418C453750B2844342BCC353`, expires 2027-05-24 |
| HASP runtime update | `Aladdin Shared\HASP` now has `hasplms.exe` 14,331,112 B, `hasplmv.exe` 4,185,832 B, `haspvlib_79264.dll` 806,632 B SHA-256 `5e6db66348c31c179c522ee695a8fb556e2e4fc3eb3a5a801f72c3e50a186d87`, `haspvlib_2147484.dll` 727,272 B, help tree, 2019 vendor XML retained |
| Residue handled | 2019 uninstall residue (`Aladdin Shared\HASP`, `ProgramData\SafeNet Sentinel`, `ProgramData\FARO\SCENE`, `LocalAppData\FARO\SCENE`, `aksdrvsetup.log`) updated/kept; see diff doc |

Analysis docs: [`docs-rea/install-diff-2027.md`](docs-rea/install-diff-2027.md),
[`docs-rea/scene-exe-analysis-2027.md`](docs-rea/scene-exe-analysis-2027.md),
[`docs-rea/scene-exe-deepdive-2027.md`](docs-rea/scene-exe-deepdive-2027.md),
[`docs-rea/licence-chain-2027.md`](docs-rea/licence-chain-2027.md),
[`docs-rea/update-channel.md`](docs-rea/update-channel.md),
[`docs-rea/version-diff-2019-2027.md`](docs-rea/version-diff-2019-2027.md).
Licence patch (2026-12-23): the 2027 startup licence gate in `SCENE.exe` was patched reversibly (`sub_1400bf260` → `mov eax,1; ret`; only 6 bytes at file offset `0xBE660`), with dated backup `SCENE.exe.bak-20261223` (SHA-256 `e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf`) and patched SHA-256 `6e0764fe4903570cc1ef84b79c5bd5331c8b04f6c5da86a9bbe2660d3eab1ece`. `iQLib.dll` was reviewed but not patched. A bounded host launch (run 6) reached `Workspace - SCENE 2027.0.1` with no visible licence dialog; the telemetry prompt was left unanswered. Details/rollback: [`docs-rea/license-bypass-patch-2027.md`](docs-rea/license-bypass-patch-2027.md) and `evidence/runtime/license-patch-2027/`.

Remaining optional workstreams in [`AGENTS.md`](AGENTS.md): release exposure,
plugin/API inventory, data formats.

## 2027.0.2.18133 — online upgrade (2026-12-26)

The next SCENE release was installed by the user with the online stub
`C:\Users\nitr0\Downloads\SCENE_Installer_Release.exe` (2,200,160 B, SHA-256
`D9732A189C90489164EF071807D115D01EC4AD2B7B924FE607839C462C8B0768`, Inno Setup
7.0.0.3, VersionInfo `2027.0.2.18133`). The stub downloaded
`SCENE_2027.0.2.18133_Setup_Online.tmp` (Inno 7.1.0, deleted after install) and
installed into `C:\Program Files\FARO\SCENE\2027.0.2.18133\` (7,872 files,
11,895,490,935 B); the 2027.0.1 tree is kept. New: `InTouch` service (automatic,
LocalSystem, running) + InTouch 2.5.69 app set, SCENE Redistributable Package
2.1.9.18133 MSI, .NET 8.0.5 desktop runtime, `Cuda_12_8.7z` (910,893,944 B) and
`TensorRT_10_16_1.7z` (1,186,324,235 B) under
`C:\Program Files\Common Files\FARO\SCENE\AI\ai-v1\dlls\`, and
`HKLM\SOFTWARE\FARO\MachineWideSettings\EnableUpdateChecking` `false` → `true`.
`SCENE.exe` 6,115,200 B SHA-256
`cd10349aa89d2cb4fe69ed3dd443e4b11fec40e8bb4ef513798dff3c7c172977`;
`iQLib.dll` 27,056,000 B SHA-256
`addfd06d548002f6222c448473067fd8bf32ef77add6dd22beafd7199201e115`.

Details: [`docs-rea/install-diff-2027-0-2.md`](docs-rea/install-diff-2027-0-2.md).
Patcher checks on this build: [`docs-rea/patch-recheck-2027-0-2.md`](docs-rea/patch-recheck-2027-0-2.md)
— `patch_scene_2027_license.py` returns `state=unknown` (gate at
`0x1400bf270` / file offset `0xBE670`, same 6-byte prologue) and
`patch_scene_2027_avx2.py` returns `refused_unknown_build` (gate at RVA
`0x1A83C` `75 65` unchanged, IAT slots moved +8 to `0x26FE28`/`0x26FE30`).
Nothing was applied to the new tree at that point; both patchers were then
updated for this build, copy round-trip tested (apply → verify → restore) and
applied to `2027.0.2.18133\SCENE.exe` at 2026-12-26 18:26 UTC: licence gate
6 bytes at `0xBE670` (`48 89 5c 24 08 44` → `b8 01 00 00 00 c3`) and AVX2 gate
1 byte at `0x19C3C` (`75` → `eb`), final SHA-256
`e5c62fc74f7332b15b624349593221630acadce33b5176d74dfd824350301d66`, backups
`SCENE.exe.bak-20261226` (vendor `cd10349a…`) and `SCENE.exe.bak-avx2-20261226`
(licence-patched `6f067e03…`); both `verify` PASS. `iQLib.dll` not patched.
Details/rollback: [`docs-rea/patch-apply-2027-0-2.md`](docs-rea/patch-apply-2027-0-2.md).
The user confirmed the patched 2027.0.2.18133 build loads without any issues
(2026-12-26 18:57 UTC); startup log `SCENE_261226_185732_22032.log`
(`"iQLib" 15.0.2.18133`) is kept at `evidence/runtime/patch-2027-0-2-launch/`.
