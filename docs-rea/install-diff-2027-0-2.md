# Install diff — FARO SCENE 2027.0.2.18133 (online installer, KAPS_I7)

- **Target artifacts:**
  - `C:\Users\nitr0\Downloads\SCENE_Installer_Release.exe` — 2,200,160 B, SHA-256
    `D9732A189C90489164EF071807D115D01EC4AD2B7B924FE607839C462C8B0768`
    (copy retained at `extracted/web-installer-2027.0.2.18133/SCENE_Installer_Release.exe`).
    Inno Setup **7.0.0.3** stub, signed `FARO Technologies, Inc.`; VersionInfo
    `FileVersion`/`ProductVersion` = `2027.0.2.18133`, `FileDescription` =
    "Downloads and installs the newest SCENE (Release)". It is a **web
    (online) installer**: the 2.2 MB stub carries no payload, only the
    downloader script inside its LZMA-compressed Inno data block.
  - Downloaded payload (not retained): `SCENE_2027.0.2.18133_Setup_Online.tmp`
    (observed: `HKLM\SOFTWARE\Microsoft\RADAR\HeapLeakDetection\DiagnosedApplications\SCENE_2027.0.2.18133_Setup_Online.tmp`
    in `after\reg\HKLM_SOFTWARE.reg`); the resulting install records
    `Inno Setup: Setup Version = 7.1.0`
    (`HKLM\...\Uninstall\{5DEAF875-4891-4798-A931-C6F04FB4E019}_2027.0.2.18133_is1`).
  - Resulting install `C:\Program Files\FARO\SCENE\2027.0.2.18133\` — 7,872 files,
    11,895,490,935 B; `SCENE.exe` 6,115,200 B SHA-256
    `cd10349aa89d2cb4fe69ed3dd443e4b11fec40e8bb4ef513798dff3c7c172977`;
    `iQLib.dll` 27,056,000 B SHA-256
    `addfd06d548002f6222c448473067fd8bf32ef77add6dd22beafd7199201e115`.
- **Date:** 2026-12-26 (before snapshot 17:31:19Z, install ~17:42–17:53Z, after
  snapshot 17:54:14Z, UTC).
- **Method / tool:** offline pair `tools/snapshot.ps1` under new root
  `C:/Users/nitr0/install-snapshots/scene-2027.0.2.18133/{before,after}` diffed
  with `tools/snapshot_diff.py`; live read-only `Get-ChildItem`/`Get-Process`/
  `sha256sum` and Python PE/byte checks. Static only: the installer was run by
  the user, not by the analysis; nothing under the install tree was modified and
  no network access was performed by the analysis.
- **Evidence location:** `evidence/raw/snapshot-diff-2027-0-2.json` +
  `evidence/raw/snapshot-diff-2027-0-2.txt`, snapshots
  `C:/Users/nitr0/install-snapshots/scene-2027.0.2.18133/{before,after}`
  (`metadata.txt`, `fs\*.tsv`, `sys\*`, `reg\*.reg`, `vendor_paths_probe.txt`,
  `snapshot_manifest.tsv`), `extracted/web-installer-2027.0.2.18133/`.
- **Confidence labels:** `observed` (snapshot/file bytes), `derived` (computed
  from observations), `inferred` (reasoning). Host: KAPS_I7, Windows 11 Pro
  10.0.26300, user `nitr0`.

## 1. Summary

- Upgrade-in-place from `2027.0.1.17980` to **`2027.0.2.18133`** via the online
  installer: the old versioned directory
  `C:\Program Files\FARO\SCENE\2027.0.1.17980\` is **left in place** (observed,
  both directories exist after install); only shortcuts, file associations,
  `App Paths` and shell tiles are re-pointed to `202702~1.181` (observed).
- The payload installer (Inno Setup **7.1.0**, `Setup Type = "full"`) adds
  **8,626 entries under `C:\Program Files\FARO`** (observed), a **new Windows
  service `InTouch`** (auto, LocalSystem, running) plus the full **InTouch 2.5.69**
  .NET 8 application set that 2027.0.1 did not have, the **SCENE Redistributable
  Package 2.1.9.18133** MSI, the **.NET 8.0.5 Desktop Runtime** (downloaded by
  the online installer into `C:\ProgramData\Package Cache`), and **~2.1 GB of
  AI runtime archives** (`Cuda_12_8.7z`, `TensorRT_10_16_1.7z`) fetched under
  `C:\Program Files\Common Files\FARO\SCENE\AI\ai-v1\dlls\`.
- The online installer **deleted its own downloaded payload** after use: no
  `2027.0.2.18133` installer file remains in `Downloads` (`UserDownloads_top`
  diff = 0) or in the (already cleaned) `%TEMP%` Inno dir
  `is-OIOFRT9WU0.tmp` (observed; `InstallSource` value in the uninstall key).
- `HKLM\SOFTWARE\FARO\MachineWideSettings\EnableUpdateChecking` flipped
  **`false` → `true`** (observed) — the new installer enables update checking
  that the 2027.0.1 install data had left disabled.
- Disk cost: free `C:` 241,324,204,032 → 225,749,229,568 B
  (**−15,574,974,464 B ≈ −14.51 GiB**, observed, includes unrelated activity).

## 2. New programs (from `after\sys\installed_apps.tsv`)

| Display name | Version | Publisher | Key |
|---|---|---|---|
| `SCENE 2027.0.2.18133 x64` | `2027.0.2.18133` | FARO Technologies, Inc. | `{5DEAF875-4891-4798-A931-C6F04FB4E019}_2027.0.2.18133_is1` (Inno 7.1.0, `Setup Type = full`, components `main,help,lidarosplugin,qmapp,scene2goapp,ufapp,areaapp,orthophotoapp,videoproapp,volumeapp`) |
| `InTouch` | `2.5.69` | FARO Technologies, Inc. | `HKLM\...\Uninstall\InTouch`, uninstaller `InTouch.InstallUtility.exe --mode FullUninstall` |
| `SCENE Redistributable Package 2.1.9.18133 (64bit)` | `2.1.9.18133` | FARO Technologies, Inc. | MSI `{BFA8259E-2ACD-4FA3-A2BB-80F9D96E137B}`, `InstallSource = C:\Users\nitr0\AppData\Local\Temp\is-OIOFRT9WU0.tmp\`, `ModifyPath = MsiExec.exe /I{...}` |
| `Microsoft .NET Host FX Resolver - 8.0.5 (x64)` | `64.20.13583` | Microsoft | `{25F6351D-21A3-4E92-964E-01E864A21AB1}` |
| `Microsoft .NET Runtime - 8.0.5 (x64)` | `64.20.13583` | Microsoft | `{26037618-FB6D-47BC-9F99-4C4323C4CEC6}` |
| `Microsoft Windows Desktop Runtime - 8.0.5 (x64)` | `64.20.13589` / `8.0.5.33617` | Microsoft | `{CE4D0B17-4E11-41F9-8C3B-73F61DFE0797}` / bundle `{f1becfe0-3a94-4d8f-ba39-c5853803edda}` |

`.NET 8.0.5` was pulled in **by this install** (not present before): its MSIs are
cached at `C:\ProgramData\Package Cache\{25F6351D…}\dotnet-hostfxr-8.0.5-win-x64.msi`
(835,584 B), `{26037618…}\dotnet-runtime-8.0.5-win-x64.msi` (27,533,312 B),
`{CE4D0B17…}\windowsdesktop-runtime-8.0.5-win-x64.msi` (30,371,840 B) and
`{f1becfe0…}\windowsdesktop-runtime-8.0.5-win-x64.exe` (644,616 B) with matching
`C:\Windows\Installer\13b35*.msi` copies (observed).

Also refreshed (already present): `Microsoft ASP.NET Core Runtime - 10.0.13 (x64)`
swidtag mtime only, plus the .NET 6.0.15 desktop runtime log line.

## 3. Filesystem

| Tree | Added | Removed | Changed |
|---|---|---|---|
| `C:\Program Files` | 9,115 (8,343 files, 772 dirs) | 0 | 1 |
| `C:\Program Files (x86)` | 0 | 0 | 1 (`Common Files\Aladdin Shared\HASP\hasplm.ini`) |
| `C:\ProgramData` | 1,091 (1,030 files, 61 dirs) | 0 | 37 |
| `C:\Windows\Installer` | 8 | 0 | 0 |
| `C:\Windows\SysWOW64` | 2 | 0 | 0 |
| `%LOCALAPPDATA%` | 63 | 24 | 94 (mostly Edge/Teams/OneDrive) |
| `%APPDATA%` | 2 | 0 | 11 |
| `C:\` top level | 0 | 1 dir (`C:\Config.Msi`) | 0 |

`Program Files` buckets: `C:\Program Files\FARO` +8,626, `C:\Program Files\dotnet`
+484 (.NET 8.0.5), `C:\Program Files\Common Files` +4,
`C:\Program Files\FARO Technologies` +1 dir (InTouch).

### 3.1 SCENE 2027.0.2.18133 directory (observed)

- 7,872 files, 11,895,490,935 B. Largest: `libcef.dll` 285,186,432 B,
  `noise_classifier.lut.bin` 100,000,008 B, `PhotoCore.ComputeEngine.dll`
  95,945,600 B, `opencv_world4.dll` 83,850,624 B (2019 `opencv_world300.dll` /
  `Ceres.dll` are replaced by `opencv_world4.dll`, `opencv_sfm4.dll`,
  `opencv_img_hash4.dll`, `ceres.1.14.0_041.dll`), `SCENE_ClassicUI.pdf` 34,574,997 B,
  `SCENE.pdf` 29,858,425 B, `iQLib.dll` 27,056,000 B.
- `SCENE.exe` and `iQLib.dll` are **new binaries** (hashes above), not the
  2027.0.1 files: `SCENE.exe` differs from the reverted 2027.0.1 image in
  2,936,665 bytes spread over 229,193 ranges (derived; typical of rebuild +
  address shifts). Same size, 7 sections, image base `0x140000000`.
- `Apps\` ships `AreaMeasurement`, `Orthophoto`, `QualityManager`,
  `SCENE_2go`, `UniformFilter`, `VideoPro`, `VolumeMeasurement`; `SCENE_2go`
  carries `Apps\SCENE_2go\A_1.4.0.0\{mac,win}\SCENE 2go.exe`
  (140,318,208 B); the app folders carry per-language manual PDFs (observed).
- `AppInstaller.exe` is in the root (observed).

### 3.2 AI runtime payload

`C:\Program Files\Common Files\FARO\SCENE\AI\ai-v1\dlls\`
- `Cuda_12_8.7z` — 910,893,944 B (mtime 2026-12-26T17:42:11Z)
- `TensorRT_10_16_1.7z` — 1,186,324,235 B (mtime 2026-12-26T17:45:08Z)
- `installations\a75036020c25ef785643bed5e3ff840f38f2e00a4056129e3ebf00250763eb7c.txt`

These are downloaded **by the installer** (mtime inside the install window), not
part of the 2.2 MB stub (observed). No payload was found for them elsewhere
(no extracted CUDA/TensorRT tree yet — the 7z archives are stored packed).

### 3.3 InTouch 2.5.69 (new)

`C:\ProgramData\FARO Technologies\InTouch\Applications\InTouch\2.5.69\` with
sub-applications `InTouch.App`, `InTouch.Service`, `InTouch.Switcher`,
`InTouch.InstallUtility`, `InTouch.FullUninstallerApp`,
`InTouch.SetupContentFileDownloader`, `InTouch.WindowsServiceStarter` plus
`SignedCatalog.cat` (observed, 1,056 new `FARO Technologies` entries).
Before this install `Applications\` held only `Licensing Manager` and
`Licensing Service\2.1.201`.

Licensing artefacts inside `InTouch.Service\` (hard-linked, mtime
2026-12-22T23:47Z = carried over from the 2027.0.1 InTouch/Licensing install):

| File | Size | SHA-256 |
|---|---|---|
| `hasp_windows_x64_79264.dll` | 6,501,096 | `cc6cf0af6c0a138bb8074c1404d4c5311680940564da8b3c245e8ec64b6535a4` |
| `hasp_windows_x64_2147484.dll` | 6,501,096 | `76a6369a969fa965fb7953edf3a4fd59c0a47b55c3b73f2192c2bb591e844e43` |
| `hasp_rt.exe` | 5,720,808 | `adea175b30da22285997515088fef39adbc182fd9a760d3b20a0fd15b4d60d5e` |
| `Faro.Licensing.InTouchClient.dll` | 43,008 | `9c88a09d972a403ef6c499a34d2753bc109788b7a4705cfadd94a31bde71d2a8` |

Also present: `hasp_windows_demo.dll`, `hasp_windows_x64_demo.dll`,
`hasp_net_standard.dll`, `libhasp_linux_{x86_64,arm64,armhf}_demo.so`,
`apidsp_windows*.dll`, `libapidsp_linux_*.so` (observed). New Sentinel LDK access
logs appeared under
`C:\Windows\SysWOW64\config\systemprofile\AppData\Local\SafeNet Sentinel\Sentinel LDK\`
(`access_79264.log`, `access_2147484.log`).

## 4. Services, drivers, tasks, firewall, certificates

- **New service:** `InTouch` — `DisplayName = FARO InTouch`,
  `ImagePath = "C:\ProgramData\FARO Technologies\InTouch\Applications\InTouch\2.5.69\InTouch.Service\InTouch.Service.exe"`,
  `Type = 0x10` (own process), `Start = 2` (auto), `ObjectName = LocalSystem`,
  state **Running** (observed: `after\sys\services_registry.txt`,
  `services_state.csv`, `sc_query_all.txt`, `processes.csv` — `InTouch.Service`
  PID 2512 and `hasp_rt.exe` PID 16428 were running at snapshot time).
- **No new drivers** (`System32_drivers` and `DriverStore_FileRepository` diffs
  are 0/0/0). `C:\Windows\aksdrvsetup.log` grew (201,908 → 204,440 B) and
  `HKLM\SOFTWARE\Aladdin Knowledge Systems\HASP\Driver\Installer\InstCount`
  incremented `2 → 3` — the bundled HASP driver installer ran again.
- **No new scheduled task, firewall rule, certificate or hosts entry**
  (`scheduled_tasks.csv` changes are Windows' own next-run-time churn;
  `firewall_rules.txt`, `certificates.txt`, `hosts.txt`, `environment.txt`
  identical).

## 5. Registry

`HKLM_SOFTWARE.reg` +558 / −45 keys; `HKCU.reg` +43 / −2; `HKU.reg` +49 / −8;
`HKCR.reg` +46 / −2; `HKLM_SYSTEM.reg` +4 (the `InTouch` service under
`ControlSet001` and `CurrentControlSet`).

Notable created/changed values (observed, `evidence/raw/snapshot-diff-2027-0-2.txt`):

- `HKLM\SOFTWARE\FARO\MachineWideSettings\EnableUpdateChecking`: UTF-16
  `false` → **`true`**.
- `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\SCENE.exe` (and the
  `WOW6432Node` twin): `...\2027.0.1.17980\SCENE.exe` → `...\2027.0.2.18133\SCENE.exe`.
- `HKCR\SCENE.App\*` and `HKCR\SCENE.ScanProjects\*` (DefaultIcon, `shell\open`,
  `shell\print`, `shell\printto`): `PROGRA~1\FARO\SCENE\202701~1.179\SCENE.exe`
  → `...\202702~1.181\SCENE.exe`.
- `HKLM\...\Uninstall\InTouch` (`DisplayVersion = 2.5.69`, `URLInfoAbout = http://www.faro.com`),
  `HKLM\...\Uninstall\{5DEAF875-4891-4798-A931-C6F04FB4E019}_2027.0.2.18133_is1`,
  `HKLM\...\WOW6432Node\...\Uninstall\{BFA8259E-2ACD-4FA3-A2BB-80F9D96E137B}`
  (SCENE Redistributable Package 2.1.9.18133).
- `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Installer\UserData\S-1-5-21-…\Products\E9528AFBDCA23AF42ABB089F9DE631B7\InstallProperties`
  (`LocalPackage = C:\WINDOWS\Installer\13b355f.msi`).
- `HKU\S-1-5-21-…\Software\FARO\SCENE\Settings\15.0\Installations\C:/Program Files/FARO/SCENE/2027.0.2.18133/`
  (new per-installation settings key with `InstalledApps` / `ActiveApps`).
- Start-menu tile state for `…\FARO\SCENE\2027.0.2.18133\{SCENE.exe,FARO.url,FaroRUS.exe,LicensingTool\FaroRUS.exe,SCENE.pdf,unins000.exe}`
  and new Start Menu shortcuts under
  `C:\ProgramData\Microsoft\Windows\Start Menu\Programs\FARO\SCENE 2027.0.2.18133 x64\`
  plus `...\FARO Technologies\InTouch\InTouch.lnk`.

## 6. Online-installer behaviour (observed / inferred)

- `SCENE_Installer_Release.exe` (Inno 7.0.0.3, 2.2 MB) ran, downloaded the
  payload `SCENE_2027.0.2.18133_Setup_Online.tmp` (Inno 7.1.0) and started it;
  Windows recorded a heap-leak diagnosis for that process name
  (`RADAR\HeapLeakDetection\DiagnosedApplications\...`), i.e. the payload process
  ended via cleanup rather than a normal exit path (inferred).
- The payload extracted its bundled pieces into
  `C:\Users\nitr0\AppData\Local\Temp\is-OIOFRT9WU0.tmp\` and ran
  `msiexec` for the redistributable, .NET 8.0.5 and VC++ 2010 x64 runtimes
  (observed: MSI/Package Cache `InstallSource`, and the `%TEMP%` MSI logs
  `Microsoft_Windows_Desktop_Runtime_-_8.0.5_(x64)_*.log`,
  `Microsoft_Visual_C++_2010_x64_Redistributable…`, `dd_vcredist_amd64_*.log`).
- InTouch installed and started its service; the SCENE setup launched
  `SCENE.exe` once (observed: `%TEMP%\SCENELogs\SCENE_261226_175305_16296.log`
  and `…175306_16928.log` are 42 B each, plus
  `%TEMP%\SCENEUsageData\2026-12-26T17-53-06-963Z_0.log`, 0 B).
- Download URL(s) are **inside** the LZMA-compressed Inno setup data block of
  the 2.2 MB stub (the visible strings contain no update/download URL; only
  Inno's own `jrsoftware.org` help URL and the DigiCert CA/CRL/OCSP URLs from
  the Authenticode chain). Recovering them requires decompressing Inno Setup 7
  data, which was dropped as not worth the effort now that the install itself
  is snapshotted — see Unknowns.

## 7. Unknowns / next probes

- **Download URLs** actually contacted by the online stub (payload host, CUDA /
  TensorRT mirrors) — not recovered. Options: decompress the Inno 7 data block
  of `SCENE_Installer_Release.exe` (block framing not yet understood; naive
  LZMA1/LZMA2 probes on the data region failed), or read the installer's own
  network traffic during a future run.
- Whether `InTouch` service reaches out (MQTT/Loggly/ApplicationInsights DLLs are
  shipped inside `InTouch.Service`) — static string review of
  `InTouch.Service\appsettings.json` and the `InTouch.Service.dll` endpoints is
  still to do (`docs-rea/update-channel.md` update).
- Whether the AI archives are unpacked at first use
  (`C:\Program Files\Common Files\FARO\SCENE\AI\ai-v1\installations\*.txt` is a
  single hash-named marker) — Unknown.
- Whether uninstalling `2027.0.1.17980` (still present) affects the new version —
  both versioned trees coexist; not tested.
- `hasp_rt.exe` (InTouch.Service) runtime behaviour — not executed or analysed.
- Whether the licence-gate / AVX2 patch sites survived the rebuild — checked
  separately in [`patch-recheck-2027-0-2.md`](patch-recheck-2027-0-2.md).
