# What the installer changed — before/after snapshot diff (FARO SCENE 2019.0.0.1457)

- Target: FARO SCENE `2019.0.0.1457` x64 installer, SHA-256 `7AD84BF23A94AB37CFBC37819BE53014BA642EF39D2C65FE15CCD67F75330081`
- Date: 2026-12-22
- Method: two full machine snapshots (`tools/snapshot.ps1`) + set diffs of `fs/*.tsv`, `sys/*` dumps and UTF-16LE registry exports (`tools/snapshot_diff.py`)
- Evidence: `C:\Users\nitr0\install-snapshots\scene2019-2019.0.0.1457\{before,after}\` (external, not committed)
- Confidence: observed unless marked derived/inferred

Two full machine snapshots were taken of the same Windows 11 host, one before
and one after the user ran the FARO SCENE 2019 installer, so that every change
in files, registry, services, drivers, tasks, firewall rules, certificates and
environment can be attributed to the installation.

| | value |
|---|---|
| Installer | `C:\Users\nitr0\Downloads\HASP AND SCENE 2019.0.0.1457_kaps\E1846_SCENE_2019.0.0.1457_wManual_x64_Setup.exe` |
| Installer size | 1,426,622,072 bytes |
| Installer SHA-256 | `7AD84BF23A94AB37CFBC37819BE53014BA642EF39D2C65FE15CCD67F75330081` |
| Installer mtime | 2021-01-25 14:38:40 UTC |
| Product installed | FARO SCENE 2019.0.0.1457 x64 (Inno Setup, app version 7.3.0.1457) |
| Snapshot script | `C:\Users\nitr0\install-snapshots\snapshot.ps1` (in-house, reusable `-Label`) |
| Snapshot root | `C:\Users\nitr0\install-snapshots\scene2019-2019.0.0.1457\` (`before\`, `after\`) |

## Snapshot timeline (UTC)

| Event | Time |
|---|---|
| `before` snapshot started / finished | 2026-12-22 21:58:36 → ~21:59:18 |
| Installer files start landing | 2026-12-22 22:16:10 |
| FARO\SCENE files written | 22:16:10 – 22:17:02 |
| `aksdrvsetup.log` / `haspdinst` run | 22:16:52 – 22:17:17 |
| SCENE launched (`SCENEUsageData` logs) | 22:16:52 and 22:17:17 |
| `after` snapshot started | 2026-12-22 22:28:35 |

* `before`: 47 files, 446.4 MB, 41.7 s. `after`: 46 files, 56.1 s.
* Disk cost: free space on C: 395,985,850,368 → 394,092,244,992 bytes
  (**1,893,605,376 bytes ≈ 1.76 GiB**).

The snapshots are not just registry dumps: each contains file listings
(`fs\*.tsv`) for Program Files, Program Files (x86), ProgramData, Local and
Roaming AppData, System32 (top + `drivers`), DriverStore\FileRepository,
SysWOW64, Windows\Installer, Windows top, C: top, user Documents/Desktop/
Downloads top, Public; plus `sys\` text dumps (uninstall keys, run keys,
services registry + `sc query`, `driverquery`, scheduled tasks, firewall rules,
environment, hosts, certificates, processes, services state, installed apps)
and UTF-16 registry hive exports split per subkey (`reg\*.reg`, with
`reg\export_log.txt`). `metadata.txt` records OS build, user, admin context,
free space and installer hash; `vendor_paths_probe.txt` records whether the
23 known HASP/Aladdin/SafeNet/FARO driver & file paths existed.

---

## 1. Programs registered (installed apps)

`sys\installed_apps.tsv`: 125 → 137 entries. Twelve new entries:

| Name | Version | Publisher |
|---|---|---|
| SCENE 2019.0.0.1457 x64 | 2019.0.0.1457 | FARO Scanner Production GmbH |
| SCENE Redistributable Package 2.0.19.1457 (64bit) | 2.0.19.1457 | |
| FARO LS 1.1.703.0 (64bit) | 7.3.0.1457 | FARO Scanner Production GmbH |
| Microsoft Visual C++ 2005 Redistributable (x64) | 8.0.56336 | |
| Microsoft Visual C++ 2008 Redistributable - x64 | 9.0.30729.6161 | |
| Microsoft Visual C++ 2010 x64 Redistributable | 10.0.30319 | |
| Microsoft Visual C++ 2012 x64 Redistributable (+ Additional/Minimum Runtime) | 11.0.61030 | |
| Microsoft Visual C++ 2013 Redistributable - x64 (+ Additional/Minimum Runtime) | 12.0.30501 / 12.0.21005 | |

Uninstall diff: `HKLM_64` 219 added lines, `HKLM_32` 94 added lines, `HKCU` 0.
Run keys: no installer persistence — only unrelated OneDrive RunOnce noise.
SCENE uninstall key is `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\{5DEAF875-4891-4798-A931-C6F04FB4E019}_is1`
(Inno Setup 5.5.9, `InstallLocation = C:\Program Files\FARO\SCENE\`).
FARO LS is MSI `{01A0A63E-E622-47B3-BAE2-F7987112DDAB}`.

---

## 2. Filesystem diff (new / removed, per root)

| Root | Added | Removed | Notes |
|---|---|---|---|
| `C:\Program Files` | 483 | 7,417 | 441 are FARO\SCENE; 2 are VC debug DLLs; 40 are `WindowsApps\Deleted` churn. **All 7,417 removals are WindowsApps noise** (0 non-WindowsApps). |
| `C:\Program Files (x86)` | 2 | 0 | the Aladdin Shared\HASP files (below) |
| `C:\ProgramData` | 163 | 789 | SafeNet Sentinel store (29), FARO (5), 3Dconnexion (5), Start Menu (6), plus Windows service/packages noise |
| `C:\Users\nitr0\AppData\Local` | 308 | 220 | FARO\SCENE dirs, `Temp\SCENEUsageData`, `Temp\rea-ghidra-*`; rest is Edge/Teams/TokenBroker/OneDrive background churn |
| `C:\Users\nitr0\AppData\Roaming` | 14 | 2 | 3Dconnexion FARO SCENE XML configs, two setup.ico, two Recent links; removed lines are Cursor sqlite WAL/SHM |
| `C:\Windows\System32` (top) | 57 | 0 | **VC++ 2005–2013 runtimes only** (atl100/110, mfc100*/110*/120*, msvcp/msvcr 100/110/120, vcamp/vccorlib, vcomp) |
| `C:\Windows\Installer` | 18 | 0 | 9 MSI packages + 9 `SourceHash{…}` files |
| `C:\Windows` (top) | 1 | 0 | `aksdrvsetup.log` |
| `C:\` (top) | 1 | 0 | `C:\msdia80.dll` |
| `C:\Windows\System32\drivers` | **0** | 0 | **no kernel driver installed** |
| `C:\Windows\System32\DriverStore\FileRepository` | **0** | 0 | **nothing** |
| `C:\Windows\SysWOW64` | 0 | 0 | nothing |
| `C:\Users\Public` | 0 | 0 | nothing |

### 2.1 `C:\Program Files\FARO\SCENE\` — 441 files, 130 top-level entries

Main binaries present after install (sizes from the snapshot):

| File | Size (bytes) | Role |
|---|---|---|
| `SCENE.exe` | 9,089,024 | main MFC/CEF application (see doc 04) |
| `libcef.dll` | ~69.8 MB | embedded Chromium (CEF) for web/online UI |
| `iQLib.dll` | 42,266,624 | FARO core library — **contains the licensing engine** (doc 04) |
| `opencv_world300.dll` | ~30 MB | computer vision |
| `Ceres.dll` | ~25.8 MB | bundle adjustment |
| `haspdinst.exe` | 17.6 MB | SafeNet HASP installer helper |
| `FaroRUS.exe` | 16.1 MB | FARO "Remote Update / Registration" tool (also uses HASP) |
| `hasp_windows_x64_79264.dll` | 4,695,040 | **genuine** SafeNet HASP runtime (doc 02) |
| `SFMPlugin.dll`, `iQ3d.dll`, `MeshLib.dll`, `SFMFreestyle10.dll`, `LSLib2.dll`, `ScannerCompensation.dll`, `Core_API.dll`, `HandlerLib.dll`, `Scene_Interfaces.dll`, `xerces-c_3_1.dll`, `ueye_api_64.dll`, … | | plugins / scan & UI libraries |

The installed `hasp_windows_x64_79264.dll` is byte-identical to the genuine
vendor runtime (SHA-256 `B5465B12…939B51A4`) — i.e. **the installer shipped its
own authentic copy and did not install the altered DLL** from the download
folder. See doc 02 for the full comparison and doc 03 for the altered DLL.

### 2.2 Sentinel HASP files outside the FARO folder

| Path | Size | Note |
|---|---|---|
| `C:\Program Files (x86)\Common Files\Aladdin Shared\HASP\haspvlib_79264.dll` | 760,832 B, SHA-256 `55a11f8161bad49de4796e6b5099b61e2a98080acc609c98b0140e6b4189f927` | HASP vendor library wrapper |
| `C:\Program Files (x86)\Common Files\Aladdin Shared\HASP\vendors\FARO_SCENE_79264_2019.0.0.1457.xml` | 21,565 B, dated 2019-01-18 | vendor/feature catalogue (see below) |
| `C:\ProgramData\SafeNet Sentinel\Sentinel LDK\d24bd63d-4380-bb2d-fabf-94109c651a97\…` | 29 entries | Sentinel LDK container store; `.434e4631`, `.46494431`, `.544f4b4e`, … obfuscated file names (ASCII-hex-encoded names obfuscated with the `k`-suffix scheme) |
| `C:\ProgramData\FARO\SCENE\` (empty), `C:\ProgramData\FARO\Freestyle\customize\companyLogo.png` | 124,957 B | shared data |
| `C:\Users\nitr0\AppData\Local\FARO\SCENE\Data\OnSiteCompensation\` | dirs only | per-user data |
| `C:\Users\nitr0\AppData\Local\Temp\SCENEUsageData\2026-12-22T22-16-52-067Z_0.log`, `…22-17-17-700Z_0.log` | 466 / 468 B | usage-telemetry logs written when SCENE started |
| `C:\ProgramData\Microsoft\Windows\Start Menu\Programs\FARO\SCENE x64\{SCENE.lnk, FaroRUS.lnk, FARO on the Web.lnk, Uninstall SCENE.lnk}` | | shortcuts |
| `C:\Users\nitr0\AppData\Roaming\3Dconnexion\3DxWare\Cfg\FARO SCENE{, Capture, Dev, LT, Process}.xml` | | 3D mouse profiles |
| `C:\msdia80.dll`, `C:\Program Files\Common Files\microsoft shared\VC\msdia90.dll`, `msdia100.dll` | | VC++ redistributable artifacts |

#### The vendor XML (`FARO_SCENE_79264_2019.0.0.1457.xml`)

This is the Sentinel "vendor description" that defines the HASP *vendor code*
and every *feature ID* the runtime is allowed to query. Top of the file:

* `<vendorid>79264</vendorid>`, `<vendorname>AZXYA</vendorname>` (obfuscated vendor label; 79264 is FARO's vendor code — it is also embedded in the DLL filename).
* Feature IDs relevant to this product:
  * `21075` `SCENE_PROCESS_BASE_2019.0`
  * `20075` `SCENE_BASE_2019.0`
  * `21074` / `20074` `SCENE_PROCESS_BASE_2018.1` / `SCENE_BASE_2018.1`
  * `21073` / `20073` `…2018.0`; `21072` / `20072` `…7.2`
  * `49999` `RevEng Developer Mode`, `40005` `RevEng 2019.0`, `49001/49002` `RevEng Capture …`, `5025/5060/5061/5062` `FARO Zone …`, plus many AsBuilt / Photogrammetry / Tc* features.
* Total file 21,565 bytes; a full feature list can be read from the installed copy.

So the licences SCENE checks are named features such as `SCENE_BASE_2019.0`
(20075) and `SCENE_PROCESS_BASE_2019.0` (21075) stored on a Sentinel HASP key.

### 2.3 What was *not* installed (important)

| Item | Evidence |
|---|---|
| No HASP / Aladdin / SafeNet kernel driver | `System32\drivers` diff 0; `DriverStore\FileRepository` diff 0; `sys\services_registry.txt` diff has no `hasp*`/`aks*`/`hardlock*` entry; `sys\sc_query_all.txt` and `driverquery.csv` contain none |
| No `hasplms` service | `C:\Windows\aksdrvsetup.log` records `Unable to start hasplms service. Windows error 1060` |
| No scheduled tasks | `sys\scheduled_tasks.csv` diff: nothing matching FARO/SCENE/HASP/Sentinel |
| No firewall rules | `sys\firewall_rules.txt` diff: no FARO/HASP entries |
| No certificate changes | `sys\certificates.txt` diff: empty |
| No environment changes | `sys\environment.txt` diff is only the user's shell `PATH` reordering (Git paths) — unrelated to FARO |
| No `HKLM\SYSTEM` service keys | registry key-name diff of `HKLM\SYSTEM` matched 0 FARO/HASP/SafeNet keys |
| Vendor-path probe (`vendor_paths_probe.txt`) | Before: all 23 ABSENT. After: only `C:\ProgramData\FARO` PRESENT; `aksdf.sys`, `hardlock.sys`, `haspflt.sys`, `aksfridge.sys`, `aksdfp.sys`, `marshall.sys`, `aksclass.sys`, `hasplms.exe`, `aksusb.dll`, `Common Files\{Aladdin Shared, SafeNet Sentinel, Thales}` etc. remain absent |

### 2.4 `C:\Windows\aksdrvsetup.log` — the failed HASP driver/licence step

`haspdinst` (SafeNet HASP installer) version 25, HASP runtime ver 7.90, ran at
22:16:52. It unpacked `srm.cab`, `hasp_windows.dll`, `haspdinst_x64.exe`,
`hhl01.cab` to a temp folder, then:

```
Unable to start hasplms service.   ../instdrv.c,4113
Windows error 1060                 (ERROR_SERVICE_DOES_NOT_EXIST)
...
hasp_update failed for C:\Users\nitr0\AppData\Local\Temp\SCENE_2019_0_Provisional_30_days.v2c with error 33
failed register ems url
```

Interpretation: the installer tried to start/register the persistent Sentinel
service `hasplms` (normally needed for soft-licences/network keys) but the
service was never registered, and the bundled **30-day provisional software
licence (`SCENE_2019_0_Provisional_30_days.v2c`) failed to apply with error 33**
(33 = `HASP_INV_VCODE` / invalid vendor-code / licence container rejection).
Result: **no HASP licence is active**; SCENE can only start in unlicensed /
trial-limbo mode unless a real HASP key (or the emulator DLL from doc 03) is present.

---

## 3. Registry diff (new keys)

Only new keys are listed; nothing was removed.

### `HKLM\SOFTWARE` — 5 new keys (before had 0 FARO keys; the 5 matched before were unrelated Windows "Sentinel" diag keys)

```
[HKEY_LOCAL_MACHINE\SOFTWARE\FARO]                                   (empty key)
[HKEY_LOCAL_MACHINE\SOFTWARE\FARO\Licenses]                          (empty)
[HKEY_LOCAL_MACHINE\SOFTWARE\FARO\MachineWideSettings]
  "EnableUpdateChecking"=REG_EXPAND_SZ "true"
[HKEY_LOCAL_MACHINE\SOFTWARE\FARO\SCENE7]                            (empty)
[HKEY_LOCAL_MACHINE\SOFTWARE\FARO\SCENE7\Settings]                   (empty)
```

No `Licenses` values were written (consistent with the failed `.v2c` update).

### `HKCU\Software` — 25 new keys under `HKCU\Software\FARO`

`FARO\SCENE\Settings` plus a full `FARO\SCENE7\Settings` tree (SCENE 7 = the
internal product name; `7.3.0.1457`):
`BitmapSettings\BitmapColorAdjustmentSettings`, `CloudUploadInternalParameters`,
`FeatureDetectionSettings`, `Installations\C:/Program Files/FARO/SCENE/`,
`Mouse3dSettingsField`, `NavigationSettingsField`, `PC2Settings`,
`PointDistributionField`, `PointLoadingField`, `PreprocessSettings`,
`ReflectionBasedCompensationDetermination`, `RegSettings`,
`ScanHalfDisplCompDetermination`, `ScanSettings\{ApdArtifactCompensationSettings,
BitmapColorAdjustmentSettings}`, `SeamLineBasedAngularCompensationSettings`.
Plus 6 shell keys (one `CloudStore` app-tile entry, five
`Start\TileProperties\…\FARO\SCENE\*` for the pinned Start tiles).

The presence of `HKCU\Software\FARO\SCENE7` + the `SCENEUsageData` logs proves
**`SCENE.exe` was started at least twice right after installation** (installer
autostart and/or user launch), i.e. the licensing code path really executed on
this machine.

### `HKLM\SYSTEM` (services / drivers)

**No change.**

---

## 4. Noise and limitations of this diff

* **WindowsApps churn**: 7,417 files disappeared and 40 appeared under
  `C:\Program Files\WindowsApps\Deleted\…` between the two snapshots (an Intel
  Arc Software MSIX update/cleanup ran concurrently). Ignore those; the
  "real" Program Files add is 443 files (441 FARO + 2 msdia DLLs).
* **Background app state**: Edge, Teams, OneDrive, TokenBroker, WebExperience
  packages changed under `ProgramData`/`LocalAppData` during the 30-minute gap;
  none reference FARO/HASP.
* **`HKLM\SAM` and `HKLM\SECURITY`** could not be exported without backup
  privilege (`HKLM_SECURITY.reg` exit 1, `HKLM_SAM.reg` 138 bytes stub). No
  security-account or LSA secret change could be verified, though nothing in
  the installer suggests one.
* **Process list diff** (461 lines) is ordinary background process churn.
* The `after` snapshot was taken 11 minutes after installation, so transient
  files deleted by the installer (temp extraction dirs, the `.v2c` staging
  file) are not visible; their trace remains in `aksdrvsetup.log`.
* Registry `.reg` exports are UTF-16LE; use `iconv -f UTF-16LE` or binary grep
  to search them (the greppable `sys\` dumps cover the common lookups).

---

## 5. Where the raw evidence lives

```
C:\Users\nitr0\install-snapshots\scene2019-2019.0.0.1457\
  before\{metadata.txt, vendor_paths_probe.txt, snapshot_manifest.tsv, fs\, sys\, reg\}
  after\{ … same layout … }
  before-snapshot.log, after-snapshot.log
```

Re-run either side with:

```powershell
powershell -ExecutionPolicy Bypass -File C:\Users\nitr0\install-snapshots\snapshot.ps1 -Label before
```

Per-root sorted path lists used for the diffs above were produced from the
`fs\*.tsv` files (column 2 = full path); compare with `comm -13 before after`.

---

## Unknowns / next probes

- **SCENE 2027.0.1.17980 install diff pending**: the pre-install baseline is
  `C:\Users\nitr0\install-snapshots\scene-new\before` (taken 2026-12-22T22:43:55Z);
  run `tools/snapshot.ps1 -Label after -Root C:/Users/nitr0/install-snapshots/scene-new
  -InstallerPath "<installer>"` once the 2027 installer has finished and SCENE is closed,
  then `python tools/snapshot_diff.py --root ...` and document the diff.
- Transient installer artefacts (temp extraction dirs, the staged `.v2c`) were
  already gone at `after` time; only `C:\Windows\aksdrvsetup.log` keeps their trace.
- `HKLM\SAM` / `HKLM\SECURITY` could not be exported without backup privilege
  (`export_log.txt`: exit 1 / 138-byte stub). No security-account or LSA-secret
  change was verified; nothing in the installer suggests one.
