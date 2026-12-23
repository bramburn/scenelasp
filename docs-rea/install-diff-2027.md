# Install diff — FARO SCENE 2027.0.1.17980 (KAPS_I7)

- **Target artifacts:** `C:\Users\nitr0\Downloads\SCENE_2027.0.1.17980-Offline_Installer.iso`
  (13,727,154,176 B, SHA-256 `11EC503C26C0D834DFAF8C8F150BAC3DA0D16CD2B3467E984948106C2354FFC2`);
  resulting install `C:\Program Files\FARO\SCENE\2027.0.1.17980\` (`SCENE.exe` 6,115,200 B
  SHA-256 `E8CE4543301CAC2E6C4047254CF9816D107F8DDC24A4AADAB84CEA17EE2D743CF`;
  `iQLib.dll` 27,059,072 B SHA-256 `5B42C667D0690658028EF30DCF152862C76173D3229FF87A9A497C350A427526`).
- **Date:** 2026-12-22 (before snapshot 22:43:55Z, after snapshot 23:56:41Z, UTC).
- **Method / tool:** offline snapshot pair `tools/snapshot.ps1` (`scene-new/{before,after}`) diffed with
  `tools/snapshot_diff.py`; live read-only `ls`/`find`/`du`/`sha256sum` under `C:\Program Files`,
  `C:\Program Files (x86)\Common Files`, `C:\ProgramData` and `C:\Windows`. Static only: nothing executed,
  nothing under the install tree modified, no network access.
- **Evidence location:** `evidence/raw/snapshot-diff-2027.json` (`generated_utc` 2026-12-22T23:58:05Z),
  snapshots `C:/Users/nitr0/install-snapshots/scene-new/{before,after}` (`metadata.txt`, `fs\*.tsv`,
  `sys\*.txt|csv|tsv`, `reg\*.reg`, `vendor_paths_probe.txt`, `snapshot_manifest.tsv`), live files as
  cited per row. Baseline for comparison: `docs-rea/install-diff-2019.md`, `install-report.md`.
- **Confidence labels:** `observed` (read from snapshot/file bytes), `derived` (computed from
  observations), `inferred` (reasoning over observations). Host: KAPS_I7, Windows 11 Pro 10.0.26300,
  user `nitr0`, SID `S-1-5-21-3637509101-1446750775-3863006301-1001`.

## 1. Summary

- The 2027 installer is **Inno Setup 7.1.0** wrapping a **FARO InTouch chain installer** plus native
  setup payloads; the 2019 install was flat Inno Setup 5.5.9 (441 files). 2027 lands a **versioned
  directory** `C:\Program Files\FARO\SCENE\2027.0.1.17980\` (4,973 files, 254 dirs, 8,075,917,032 B
  `du -sb`, observed) and **keeps most 2019 install residue** (MSI entries, `ProgramData\FARO\SCENE`, vendor XML) **while updating/expanding the Aladdin HASP runtime in place** (observed; §7, §9).
- New companion stack that did **not** exist in 2019: `FARO Technologies\InTouch` .NET service/manager
  (`ProgramData\FARO Technologies`, 620 files, 268,547,270 B, observed), **`Faro.Licensing.Server.exe`**
  service `licensing.service` (added in `after\sys\sc_query_all.txt` L932-940, observed) with
  **Eclipse Mosquitto 2.1.2** broker (`C:\Program Files\Mosquitto`, 97 files, 9,726,844 B, observed),
  and a **Sentinel LDK runtime refresh** to HASP driver 10.32 / hasp_rt 32.0 build 196236 / RTE 10.31
  (`before`→`after` `C:\Windows\aksdrvsetup.log`, observed; see §6).
- New dependencies installed alongside: .NET runtimes (6.0.15, 8.0.5, 10.0.13), VC++ v14 14.52.37029,
  VC++ 2010 x64 10.0.40219 (replacing 10.0.30319), Mosquitto (observed, `sys\installed_apps.tsv`
  +33 / −4 entries).
- 5,407 new paths under `C:\Program Files\Common Files\FARO\SCENE\AI\ai-v1\models` (7,873,413,869 B,
  15 files, observed) add local LLM/segmentation models (`Sam3`, `gemma-4-E2B`, `RealESRGAN`).
- Free space on C: fell 390,957,862,912 → 359,309,668,352 B (−31,648,194,560 B; metadata observed)
  — dominated by the 13.7 GB ISO download + installed payloads, not all install footprint.

## 2. Snapshot & metadata

| Field | before | after |
|---|---|---|
| `started_utc` | 2026-12-22T22:43:55.2912713Z | 2026-12-22T23:56:41.4595774Z |
| `installer_path` | (empty) | `C:/Users/nitr0/Downloads/SCENE_2027.0.1.17980-Offline_Installer.iso` |
| `installer_sha256` | (empty) | `11EC503C...354FFC2` (see header) |
| `installer_size` | (empty) | 13,727,154,176 |
| `free_bytes_C` | 390,957,862,912 | 359,309,668,352 |
| OS / PS | Win 11 Pro 10.0.26300 64-bit / 5.1.26100.10248 | identical |

Source: `scene-new/{before,after}/metadata.txt` (observed), `evidence/raw/snapshot-diff-2027.json`
`.metadata`. `HKLM\SECURITY`/`SAM` exports are empty in both snapshots (`reg/LKLM_SAM.reg` 138 B),
expected without backup privilege (observed).

## 3. Filesystem footprint

Per-root adds/removes derived from `evidence/raw/snapshot-diff-2027.json` `.fs` buckets (observed):

| Snapshot root | before | after | added | removed | changed |
|---|---|---|---|---|---|
| `ProgramFiles` | 71,752 | 78,776 | 7,024 (6,689 F / 335 D) | 0 | 2 |
| `ProgramFiles_x86` | — | — | 1,896 (1,728 F / 168 D) | 0 | — |
| `ProgramData` | 6,096 | 7,117 | 1,154 (1,057 F / 97 D) | 133 | 106 |
| `LocalAppData` | 47,580 | 49,033 | 1,689 (1,654 F / 35 D) | 236 | 741 |
| `RoamingAppData` | 1,146 | 1,158 | 14 / dirs | 2 | — |
| `DriverStore_FileRepository` | — | — | 23 (20 F / 3 D) | 0 | 1 |
| `SysWOW64` | — | — | 3 (1 F / 2 D) | 0 | 1 |
| `Windows_Installer` | — | — | 66 (58 F / 8 D) | 6 | — |
| `System32_top` / `System32_drivers` | — | — | 1 / 1 | 0 | 48 / 2 |
| `Windows_top` | — | — | 0 | 0 | 3 (`aksdrvsetup.log` 3,395→201,908 B) |
| `C_top` | — | — | 1 D (`C:\Config.Msi`, empty) | 0 | 4 |
| `Public`, `UserDesktop`, `UserDocuments` | 36 | 36 | 0 | 0 | — |

`ProgramFiles` added buckets: `FARO` 5,229 (installs 2027 tree; count includes `FARO\SCENE\
2027.0.1.17980` root dirs; live `find` gives 4,973 F + 254 D), `dotnet` 1,661 (live 1,604 F,
538,854,381 B), `Mosquitto` 107 (live 97 F), `Common Files` 24 (live `Common Files\FARO\SCENE\AI`:
15 files, 7,873,413,869 B), `FARO Technologies` 3 (two directory links
`Program Files\FARO Technologies\{Licensing Manager,Licensing Service}` → `ProgramData\FARO
Technologies\InTouch\Applications\*\2.1.201`, observed).

Live 2027 install tree (`du -sbc`, observed): `aiserver` 5,933,415,426 B (CUDA/TensorRT DLLs,
`ailib.dll` 144,956,288 B, `aiserver.exe` 5,804,928 B SHA-256 `AF33208D...`), `Apps` 636,136,193 B
(`SCENE_2go` 501,271,090 B), `libcef.dll` 285,186,432 B, `HtmlResources` 187,849,723 B,
`els-sdk` 140,728,064 B, `noise_classifier.lut.bin` 100,000,008 B, `PhotoCore.ComputeEngine.dll`
95,945,600 B, `opencv_world4.dll` 83,850,624 B, `LicensingTool` 59,222,227 B, `XMLToPDF` 57,328,870 B,
`Languages` 53,129,224 B, `locales` 52,274,440 B, `SCENE_ClassicUI.pdf` 34,574,997 B; top-level
154 files + 20 dirs. Key files: `SCENE.exe` 6,115,200 B, `iQLib.dll` 27,059,072 B, `unins000.exe`
4,428,160 B, `FARO.url` 45 B (`URL=http://www.FARO.com`). `FaroRUS.exe` lives in
`LicensingTool\` (16,116,261 B SHA-256 `E0F4C4D0...`), not the root (observed).

`ProgramData\FARO Technologies` breakdown (observed): `InTouch\Applications\{Licensing Manager,
Licensing Service}\2.1.201` (391 paths added bucket), `InTouch\Repository` (259), `InTouch.db`
344,064 B, `InTouch\Flow\CatalogRequest.json` 16,540 B, `Licensing\app.data` 45,056 B,
`global.settings` 146 B (`Culture 2057`, GDPR entry for `nitr0` "licensing service" Choice=false),
`Logs\{InTouch,Licensing Service,Setups}`. `Logs\Setups\HASPDriverDeploy\...log` and
`Logs\Licensing Service\20261222.log` are the installation-time service logs cited in §6/§8.

## 4. Installed programs delta

`sys/installed_apps.tsv` 135 → 164 rows, +33 / −4 (`snapshot-diff-2027.json` `.sys`). Observed new:

- **SCENE 2027.0.1.17980 x64** 2027.0.1.17980 — FARO Technologies, Inc. —
  `C:\Program Files\FARO\SCENE\2027.0.1.17980\` — uninstall `{5DEAF875-4891-4798-A931-C6F04FB4E019}_2027.0.1.17980_is1`
  (same 2019 Inno AppId with version suffix).
- **SCENE Redistributable Package 2.1.9.17980 (64bit)** — `{3ED6C500-B6AD-4A49-8EED-0DE8EAB72399}`.
- **Licensing Manager** 2.1.201 — `...\Licensing Manager\2.1.201\FARO Licensing Manager.exe`
  (228,864 B SHA-256 `EE59C62E7B27BB10A12A3775A3E267EDB0749D03E141BEA7CA47D0FB32DD52F8`).
- **Licensing Service** 2.1.201 — `...\Licensing Service\2.1.201\Faro.Licensing.Server.exe`
  (177,664 B SHA-256 `B0490F4C1714915EACC7F0042992EE0C69217A1E85F95C635BF42EAD669CB6C2`).
- **Eclipse Mosquitto MQTT broker (64 bit)** 2.1.2 — `Mosquitto64` (`mosquitto.exe` 343,040 B
  SHA-256 `DAA688DB...`).
- **.NET** Host/FX Resolver/Runtime 10.0.13, 8.0.5, 6.0.15; ASP.NET Core Runtime 10.0.13
  (two ProductCodes); Windows Desktop Runtime 6.0.15, 8.0.5, 10.0.13.
- **VC++ 2010 x64 Redistributable 10.0.40219** `{1D8E6291-...}` + KB2151757/2467173/2524860/
  2544655/2549743/2565063/982573 patch rows; **VC++ 2022 X64 / v14 14.52.37029**
  (`{24486C0E-...}`, `{B3040AC3-...}`, `{be2c4202-...}`).

Removed 4: VC++ 2010 x64 10.0.30319 `{DA5E371C-...}`, VC++ 2015-2022 14.44.35211
`{d8bbe9f9-...}` and its 14.44.35211 Minimum/Additional runtimes ({43B0D101-...}, {86AB2CC9-...}).
`ProgramData\Package Cache` mirrors this: +51 paths (dotnet 6/8/10 + VC 14.52.37029 caches, payload
`windowsdesktop-runtime-6.0.15-win-x64.exe`) / −13 (14.44.35211 and `{d8bbe9f9-...}\VC_redist.x64.exe`,
observed). `LocalAppData\Temp\.net\licensing_installer\<random>\` holds the InTouch installer staging
(`Assets\{_InTouchContent.7z.001 139,886,794 B, _PayloadContent.7z.001 160,907,472 B,
FAROCertificate.cer 2,036 B, mosquitto-2.1.2-install-windows-x64.exe 27,068,694 B,
aspnetcore-runtime-10.0.13...exe, windowsdesktop-runtime-10.0.13...exe, vcredist_x64.exe}`,
`InTouch.Bootstrap.dll`, `FARO.Presentation.dll`; observed) — installer residue left behind.

## 5. Registry & shell integration

Key counts (`.registry`): `HKLM_SOFTWARE` 431,877 → 433,770 (+2,187 / −294); `HKCU` 11,840 →
12,069 (+244 / −15); `HKU` 22,229 → 22,485 (+280 / −24); `HKCR` 188,458 → 188,680 (+267 / −45);
`HKLM_SYSTEM` 79,644 → 79,718 (+208 / −134). Diffing the decoded `*.reg` exports shows **zero removed
keys matching FARO/SCENE/HASP/Sentinel/Aladdin/Mosquitto/InTouch/Licensing** in any hive (derived).

New/updated FARO keys (observed, `.registry.*.notable_keys_added` + raw `*.reg`):

- `HKLM\SOFTWARE\FARO` pre-existed (2019 residue: `Licenses`, `MachineWideSettings`,
  `SCENE7\Settings`). 2027 adds `HKLM\SOFTWARE\FARO\SCENE\Settings\15.0`.
  `HKLM\SOFTWARE\FARO\MachineWideSettings\EnableUpdateChecking` changed REG_SZ `true` → `false`
  (`.registry.HKLM_SOFTWARE.reg.matched_values_changed`; hex(2) values in `before/after/reg/HKLM_SOFTWARE.reg`).
- `HKCU\Software\FARO\SCENE\Settings\15.0` subtree (47 new HKCU/HKU keys), incl. `Installations\
  C:/Program Files/FARO/SCENE/2027.0.1.17980/`, `RegSettings`, `BitmapSettings\BitmapColorAdjustmentSettings`
  (`AutoFilterBrightness="0.5 0.7 "`, `AutoFilterNumSegments="15 15 "`, `AutoFilterWeightRGBMean=0.2`,
  `AutoFilterWeightRGBMax=0.8`, `AutoFilterBrightReduceMax=0.4`, `AutoFilterDarkEnhanceMax=0.9`, ...),
  `PreprocessSettings\{Blink,FocusScan,Generic}`, `SphereXGSettings`,
  `CloudUploadInternalParameters`, `PC2Settings`, `PointLoadingField`, `FeatureDetectionSettings`,
  plus `CefLoggingEnabled=false`, `CefLoggingLevel=-1`, `AIEnableTranslationsForSegmentation=true`,
  `AIDisabled=false`, `E57ExportLevelPanoramaPictures=true`, `PC2ResidentPointsVramBudgetMB=-1`,
  `MovementQualityAdaptive=true`, `HardwareWarning=0`.
- `HKCU\Software\FARO\OnSiteCompensation\Settings` (new).
- `HKLM\SOFTWARE\Classes` file associations: `LaserScan` (`DefaultIcon` `SCENE.exe,2`; shell
  open/print/printto DDE commands), `SCENE.App` ("SCENE App", icon `,4`, DDE `[open("%1")]`,
  `[print("%1")]`, `[printto("%1","%2","%3","%4")]`), `SCENE.ScanProjects` ("SCENE Scan Project",
  icon `,3`) — matches Inno task `registerdoctypestask` (HKLM_SOFTWARE Uninstall key
  `Selected Tasks = "desktopicon,registerdoctypestask"`).
- Uninstall keys: `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\
  {5DEAF875-...}_2027.0.1.17980_is1` (Inno 7.1.0; `EstimatedSize` 0x00e48f85; Deselected components
  `lidarosplugin`; Deselected tasks `updatecheckertask,desktopicon\version`),
  `Uninstall\Licensing Manager`, `Uninstall\Licensing Service`,
  `WOW6432Node\...\Uninstall\{3ED6C500-...}` (EstimatedSize 0x0006efba),
  `WOW6432Node\...\Uninstall\Mosquitto64`.
- `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{FARO Licensing Manager.exe,
  Faro.Licensing.Server.exe}` + `WOW6432Node` equivalents.
- `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Schedule\TaskCache\Tree\FARO` (task registry
  entry; see §6 for the task file).
- Start menu (`ProgramData\Microsoft` bucket): `Start Menu\Programs\FARO\SCENE
  2027.0.1.17980 x64\{SCENE.lnk, FaroRUS.lnk, SCENE Manual.lnk, FARO on the Web.lnk, Uninstall SCENE.lnk}`
  and `Start Menu\Programs\FARO Technologies\Licensing Manager\FARO Licensing Manager.lnk`; old
  `Start Menu\Programs\FARO\SCENE` (2019) persists (observed in HKCU TileProperties; file listing
  not re-dumped). `HCU`/Start `TileProperties\...\FARO\SCENE\2027.0.1.17980\{SCENE.exe, FaroRUS.exe,
  SCENE.pdf, FARO.url, LicensingTool\FaroRUS.exe, unins000.exe}` added alongside the 2019 keys.
- `HKCU\Software\Microsoft\Installer\Products\005C6DE3DA6B94A4E8DED08EAE7B3299` (+ `SourceList`) =
  2019-residue MSI product (see §9).

Desktop shortcut: Inno task `desktopicon` was selected, but the snapshot's `UserDesktop`
(`C:\Users\nitr0\Desktop`) is `MISSING` (profile uses OneDrive redirection). Live
`C:\Users\nitr0\OneDrive\Desktop\SCENE.lnk` (1,099 B, mtime 2026-12-22 23:46) exists — observed
outside the snapshot; snapshot diff cannot prove it (see §10).

2019 residue still registered in `after` (observed `.sys.installed_apps.tsv` /
`WOW6432Node\...\Uninstall`): **FARO LS 1.1.703.0 (64bit)** `{01A0A63E-E622-47B3-BAE2-F7987112DDAB}`,
**SCENE Redistributable Package 2.0.19.1457 (64bit)** `{FE9849E5-9882-4161-86CE-A0BE509601C3}`,
and the orphan MSI product key `{d8bbe9f9-7c5b-42c6-b715-9ee898a2e515}` present before (removed
from Apps but key persists in before; not in after Uninstall hits — see §9). The 2019 Inno uninstall
key `{5DEAF875-...}_is1` is gone; only `_2027.0.1.17980_is1` remains.

## 6. Services, drivers, firewall, certificates, tasks

- **Services** (`sys/services_state.csv`, `sys/sc_query_all.txt`, observed after): new RUNNING services
  **`licensing.service`** ("FARO Licensing Service", WIN32_OWN_PROCESS, accepts shutdown,
  `after\sys\sc_query_all.txt` L932-940), **`mosquitto`** ("Mosquitto Broker", L1082-1090).
  **`hasplms`** ("Sentinel LDK License Manager", L693-701) was already registered/running from 2019
  (before snapshot `services_state.csv`; 2019 `sc_query` present). No `aks*` kernel service in
  `sc_query_all.txt`.
- **Drivers / DriverStore:** `DriverStore_FileRepository` +3 driver packages (23 paths, observed):
  `akshasp.inf_amd64_50224232b653263d` (`akshasp.sys` 69,576 B, `akshsp53.dll` 74,680 B),
  `akshhl.inf_amd64_c0310c7e49015fb9` (`akshhl.sys` 68,560 B, `akshhl33.dll` 279,992 B),
  `aksusb.inf_amd64_d770553fca0ccaee` (`aksclass.sys` 31,176 B, `aksusb.sys` 313,784 B,
  `akshasp.sys`, `akshhl.sys`, `aksusb5.dll`, `aksusb.cat`), all files dated 2026-06-03.
  `HKLM\SOFTWARE\Aladdin Knowledge Systems\HASP\Driver\Installer` (and Classes copy) added with
  `InstCount=2`, `Version="10.32.198361.1"`, `DrvPkgVersion="10.32"`, `akshasp.inf=oem116.inf`,
  `akshhl.inf=oem117.inf`, `aksusb.inf=oem118.inf` (`.registry.HKLM_SOFTWARE.notable_keys_added`).
  Driverquery delta is only Windows `PrjFlt`/`prjflt.sys` (+ `ProjectedFSLib.dll`), i.e. OS noise —
  HASP drivers are installed as driver-store packages / service, no new class in
  `sys/driverquery.csv` (observed). `SysWOW64\hlvdd.dll` 206,800 B added; 2 new
  `SysWOW64\config\systemprofile\AppData\Local\SafeNet Sentinel\Sentinel LDK` dirs.
- **Firewall:** two new inbound allow rules named **"Sentinel License Manager"**
  (Domain,Private; UDP and TCP; LocalPort `80,1947`; `after\sys\firewall_rules.txt` L2-28;
  `before` count 0, `after` count 2) — created by `haspdinst.exe` (inferred from installer log
  ordering). `faroCdConfig.json` declares `"FirewallRules": []` for both licensing apps.
- **Certificates:** one new certificate thumbprint `CD3CFA6A23F0B7A8418C453750B2844342BCC353`
  added to **LocalMachine\TrustedPublisher** and **CurrentUser\TrustedPublisher**
  (`after\sys\certificates.txt` L139, L141): `CN="FARO Technologies, Inc.", OU=FARO Technologies,
  L=Lake Mary, S=Florida, C=US, SERIALNUMBER=P92000014247, Private Organization`, expires
  2027-05-24T00:59:59+01:00 — matches staged `Assets\FAROCertificate.cer` (2,036 B) from the
  InTouch installer.
- **Scheduled tasks:** `sys/scheduled_tasks.csv` has no FARO/SCENE/HASP/Sentinel rows in either
  snapshot; `after\sys\tasks_folder.txt` shows the folder `C:\Windows\System32\Tasks\FARO`
  (mtime 2026-12-22T23:47:02Z) but no listed task files (observed). Task registry tree key exists
  (§5) — task either empty/placeholder or created and deleted (inferred).
- `hosts.txt`, `runkeys.txt`, `environment.txt` diffs: only OS/background churn; `runkeys` no FARO
  entries (observed `.sys`).

## 7. HASP / Sentinel runtime update (observed)

Before snapshot `after` state of `C:\Program Files (x86)\Common Files\Aladdin Shared\HASP\`
(1,687 files, 165 dirs, 56,885,666 B live `du -sb`) — 2019 left only `haspvlib_79264.dll`
(760,832 B, mtime 2026-12-22 22:16:52) and `vendors\FARO_SCENE_79264_2019.0.0.1457.xml` (21,565 B,
2019-01-18). The 2027 installer drops the full Sentinel LDK administrator/runtime tree (+1,848 paths):
`hasplms.exe` 14,331,112 B SHA-256 `4AE08FDC62F6C0B11F18D973069D5AD70550FDEE7ECB79D086FD4135CC0A4640`,
`hasplmv.exe` 4,185,832 B SHA-256 `7D297B52CCA50BA8E8A262AD3A2E7291929D9B6CBC9987E15B681E6DB12E10ED`,
`haspvlib_79264.dll` **806,632 B** SHA-256 `5E6DB66348C31C179C522EE695A8FB556E2E4FC3EB3A5A801F72C3E50A186D87`
(overwritten in place), `haspvlib_2147484.dll` 727,272 B SHA-256 `76FD3CAC5F20521A42343114EEDC5C02AD9E7B333EE0BE5A4799101859EDE76B`,
`hasplm.ini` 1,578 B, `identity.db` 36,864 B, `name.db` 49,152 B, `help\{en,de,es,fr,it,ja,ru,zh-CN,
zh-TW,...}` (Magnific/htm) and `templates\{de,es,fr,it,ja,ru,zh-CN}.22.0.alp`, `log\`, `access.log`;
`vendors\` still contains only the 2019 XML (no new vendor XML — inferred that the 2019 vendor library
is reused).

Installer evidence (`ProgramData\FARO Technologies\Logs\Setups\HASPDriverDeploy\HASPDriverDeploy_20261222_8cfb3c45-1141-4cd1-97d1-39e86599ad64.log`, observed):
`No HASP driver installed version detected` → `HaspDriver install attempt 1` →
`HASP driver 10.32 installed` → `Local haspvlib_79264.dll version (7.80.1.78210) is older than
installer version (10.31.1.196236). Installing`; `haspvlib_2147484.dll version (10.31.1.196236)
equal or newer ... Skipping`; `hasplms stopped`/`started`; result `[haspdinst.exe] => [Installed]`,
`[haspvlib_79264.dll] => [Installed]`, `[haspvlib_2147484.dll] => [NotNeededNewerVersionInstalled]`.

`C:\Windows\aksdrvsetup.log` (grew 3,395 → 201,908 B, mtime 2026-12-22 23:48:50, observed):
contains both the 2019 run (`haspdinst 25 ver 7.90//7.90`, 22:16:52, and the 2019 `Unable to start
hasplms` error 1060) and the 2027 run (`haspdinst 25 ver 10.32//10.32` at 23:47:23, then `8.13`
wrapper at 23:48:49, `Install returned 0 0`, extraction to `C:\WINDOWS\system32\setup\aladdin\
hasphl\`); the HASP package is now **10.32 / hasp_rt 32.0 build 196236 / RTE 10.31**
(`HKLM\...\HASP\Driver\Installer Version 10.32.198361.1`; user log
`C:\Users\nitr0\AppData\Local\SafeNet Sentinel\Sentinel LDK\access_{79264,2147484}.log`:
`Application startup, using hasp_rt 32.0 build 196236 32 bit, RTE 10.31`, observed).

`hasplm.ini` (observed) header `Version 32.1 1.198361 at kaps_i7`, `Tue, 22 Dec 2026 23:48:50 GMT`;
`[SERVER] name=kaps_i7`, `[REMOTE] broadcastsearch=1`, `serversearchinterval=30`,
`[EMS] emsurl = http://localhost:8080`, `http://127.0.0.1:8080`, `https://faro.sentinelcloud.com`
(static strings only; not contacted). `error.log` contains one benign `Failed UDP recvfrom()
(syserr 10054/WSAECONNRESET)` at 23:47:32.

Sentinel LDK data (`ProgramData\SafeNet Sentinel` bucket +64, observed): new container dirs
`ProgramData\SafeNet Sentinel\Sentinel LDK\{7e5e945a-21ae-fb75-796a-bf51ebbc57b8,
97a69821-5123-436c-2ca8-96815b50e9e7}` (32 entries each); the 2019 container
`d24bd63d-4380-bb2d-fabf-94109c651a97` persists. `Program Files (x86)\Common Files\SafeNet Sentinel\
Sentinel LDK\storage\{db0,id0\sk*,id1\sk*}` added (48 paths, `db0` 8,192 B, zero-length slots).
SCENE's bundled HASP installer copy in `LicensingTool\`: `hasp_windows_x64_79264.dll` 4,795,392 B
SHA-256 `621E5FB6C9B241116581A3A2C9FEB1027D64549A310A9CA3C80CB7A6D5481198`, `haspdinst.exe`
23,076,704 B SHA-256 `435D6281818BF51A0AB3FF5441EC41AD6A080764ACB91091E80C536FF8CA1918`,
`hasp_net_windows.dll` 122,992 B, `sntl_adminapi_windows_x64.dll` 129,136 B, `apidsp_windows_x64.dll`
312,468 B, `haspdinst.exe` + `FARO.SCENE.LicensingTool.exe` 80,096 B SHA-256 `A6336D75...`.

## 8. Licensing service, Mosquitto, ProgramData & user data

- **FARO Licensing Service** (`ProgramData\FARO Technologies\InTouch\Applications\Licensing Service\
  2.1.201`, observed): ASP.NET Core .NET 10 service (`Faro.Licensing.Server.exe` + `.dll` 140,800 B,
  `Faro.Licensing.Service.Library.dll` 411,136 B, `Faro.Licensing.Sentinel.dll` 203,264 B,
  `Faro.Licensing.Core.dll` 66,560 B, `Faro.Licensing.Persistence.dll` 66,560 B, `Faro.Licensing.I18n.dll`
  136,192 B, `appsettings.json` 230 B, `faroCdConfig.json` 2,773 B, SQLite `e_sqlite3`).
  `appsettings.json` contains `"UrlManagerLink": "https://urlmanager.faro-cloud.com/api/v1"` (static
  string). `faroCdConfig.json` lists prerequisites `AspNetCore_10.0.13`, `NETCoreDesk_10.0.13`,
  `HASPDriverDeploy_1.0.42`; ApplicationType WindowsService, ServiceName `licensing.service`, and a
  `Licensing Manager` entry ("Launches the Licensing Manager for FARO Creaform and FARO Insight
  products"). Service log `Logs\Licensing Service\20261222.log` (observed): `Service starting` 23:47:40,
  `Creating database.`, `Cloud Environment: "Prod"`, stop 23:51:28, restart 23:52:09, `Cloud
  Environment: "Prod"`. `Logs\Setups\LicensingManager\...\20261222-00001.log` 46,450 B and
  `Logs\InTouch\InTouch.Service\20261222-00001.log` 38,820 B record the InTouch setup.
- **InTouch** (`ProgramData\FARO Technologies\InTouch.db` 344,064 B, `InTouch\Repository` 259 paths,
  `InTouch\Flow\CatalogRequest.json`; observed) is the FARO InTouch app-catalog/update service
  datastore behind the two services; `global.settings` GDPR record for `nitr0` written during setup.
- **Mosquitto** (`C:\Program Files\Mosquitto`, 97 files, 9,726,844 B; observed): `mosquitto.exe`
  343,040 B, `mosquitto.conf`, `dashboard\`, plugins (`mosquitto_dynamic_security.dll`,
  `mosquitto_persist_sqlite.dll`, `mosquitto_sparkplug_aware.dll`), OpenSSL `libcrypto-3-x64.dll`/
  `libssl-3-x64.dll`, `sqlite3.dll`, `Uninstall.exe`; service `mosquitto` RUNNING (§6). Its config
  was not read in this pass; assume bundled local MQTT bus for InTouch/SCENE (inferred).
- **ProgramData\FARO** (distinct 2019 dir, observed): +4 paths `Freestyle\customize\{cam2Logo.png
  66,997 B, companyLogo.png 66,651 B}` (mtime 2026-12-03T11:03:26Z — both `2026-12-03` means payload
  placeholder timestamp, inferred from same-day payload mtimes across the 2027 tree).
  `ProgramData\FARO\SCENE` (2019 residue) unchanged.
- **RoamingAppData** (+14 / −2, observed): `3Dconnexion\3DxWare\Cfg` 8 paths (FARO SCENE 3DxWare
  profiles, mtime 2026-12-03) and `Microsoft` 6 paths incl. `Installer\{3ED6C500-...}` (MSI
  `SCENE Redistributable Package 2.1.9.17980` product registration).
- **LocalAppData** (+1,689 / −236, observed): `SafeNet Sentinel\Sentinel LDK\access_{79264,2147484}.log`,
  `ASP.NET` 3 (data protection keys), `Temp\.net\licensing_installer` staging (see §4), plus
  background churn in `Temp` (+827), `Microsoft` (+714/−130), `Packages` (+136/−89), `zword` 4,
  `Cursor` 2. `LocalAppData\FARO\SCENE\Data\OnSiteCompensation` (4 paths, 2019 residue) persists.
  `LocalAppData\Temp\SCENEUsageData\*.log` from the 2019 run were removed (16 files) by Temp cleanup,
  not by the installer (inferred: sporadic mtimes, no FARO trace in setup logs).
- **ProgramData\SafeNet Sentinel** +64 / **ProgramData\Package Cache** +51 / **USOShared** churn —
  see §4 and §7. `ProgramData\Microsoft` +354/−116 is Windows (Defender/NetFramework/Start Menu
  entries of §5) noise.

## 9. 2019 residue vs 2027 additions

Persisting 2019 leftovers after the 2027 install (observed):

Note: not all 2019 leftovers were untouched — `C:\Program Files (x86)\Common Files\Aladdin Shared\HASP\` was expanded and `haspvlib_79264.dll` overwritten in place (see §7); persistent items below are the ones retained from 2019.

| Item | Evidence |
|---|---|
| `C:\Program Files (x86)\Common Files\Aladdin Shared\HASP\vendors\FARO_SCENE_79264_2019.0.0.1457.xml` | live ls, 21,565 B, 2019-01-18 |
| `HKLM\SOFTWARE\FARO\{Licenses, MachineWideSettings, SCENE7\Settings}` | raw `reg/HKLM_SOFTWARE.reg` before/after |
| `HKCU\Software\FARO\SCENE7\Settings\*` (30 keys incl. `Installations\C:/Program Files/FARO/SCENE/`) | raw `reg/HKCU.reg` before/after |
| TileProperties `...\FARO\SCENE\{FARO.url, FaroRUS.exe, SCENE.exe, unins000.exe}` | `.registry.HKCU` notable |
| `ProgramData\FARO\SCENE`, `ProgramData\SafeNet Sentinel\...\d24bd63d-...`, `ProgramData\FARO\Freestyle` | `.fs.ProgramData` before listing |
| Apps: FARO LS 1.1.703.0, SCENE Redistributable 2.0.19.1457 (+ Uninstall keys `{01A0A63E-...}`, `{FE9849E5-...}`) | `after/sys/installed_apps.tsv` L22, L89 |
| `LocalAppData\FARO\SCENE\Data\OnSiteCompensation` | `.fs.LocalAppData` before |
| `C:\Windows\aksdrvsetup.log` (2019 segment + 2027 append) | live file + snapshot mtime |

`C:\Windows\System32\setup\aladdin\hasphl\*` (48 changed System32 paths) was already present from
2019 and overwritten by the 2027 `haspdinst.exe` extraction (observed mtimes/diff counts).
`C:\ProgramData\FARO\Freestyle\customize\*` and `RoamingAppData\3Dconnexion\3DxWare\Cfg\*` carry
2026-12-03 payload timestamps, i.e. new 2027 payload data, not old residues (inferred).

Clean-ups / replacements by 2027: 2019 VC++ 2010 10.0.30319 → 10.0.40219 (+ KB rows);
VC++ 2015-2022 14.44.35211 → 2022/v14 14.52.37029; 2019 `haspvlib_79264.dll` 7.80.1.78210 →
10.31.1.196236; 2019 Inno uninstall key replaced by version-suffixed key; 2019 `Temp\SCENEUsageData`
logs gone.

## 10. Unknowns / next probes

- **Desktop shortcut:** snapshot `UserDesktop` path (`C:\Users\nitr0\Desktop`) is `MISSING`
  (OneDrive redirection); live `C:\Users\nitr0\OneDrive\Desktop\SCENE.lnk` (23:46) suggests the
  `desktopicon` task ran. Next: record `OneDrive\Desktop` in `snapshot.ps1` roots or hash the `.lnk`
  and inspect its target/arguments via REA `inspect_windows_shortcut`.
- **FARO scheduled task:** `TaskCache\Tree\FARO` + `Tasks\FARO` folder exist but
  `sys/scheduled_tasks.csv` and `tasks_folder.txt` list no task. Next: enumerate
  `C:\Windows\System32\Tasks\FARO` live (including hidden) and check Task Scheduler operational log.
- **Residue/foreign entries:** `HKCU\Software\Microsoft\Installer\Products\005C6DE3DA...` and
  `{d8bbe9f9-...}` orphan products, plus `{01A0A63E-...}`/`{FE9849E5-...}` MSI pairs — confirm which
  are 2019 leftovers vs 2027 side-effects via `HKCR\Installer\Products` and MSI `ProductState`.
- **FARO LS 1.1.703.0** (version string 7.3.0.1457) is registered but had no files added by 2027 —
  verify whether its MSI cache is still consistent (`ProgramData\Package Cache` had only
  `{d8bbe9f9-...}` removed, no `{01A0A63E-...}` entries).
- **Mosquitto configuration & endpoints:** `C:\Program Files\Mosquitto\mosquitto.conf`, dashboard
  port and any external bind were not inspected; statically read the conf and compare against
  `faroCdConfig.json`/`appsettings.json` endpoints (`https://urlmanager.faro-cloud.com/api/v1`,
  `https://faro.sentinelcloud.com`, `localhost:8080`) — do not contact them.
- **InTouch.db contents / update channel:** database schema (344,064 B) and `CatalogRequest.json`
  (16,540 B) not parsed in this pass; next: `inspect_sqlite_database` on a copy and JSON parse of the
  catalog request to enumerate update hosts (static only).
- **HASP certificate/trust:** `CD3CFA6A...` (FARO Technologies, Inc.) expiry 2027-05-24; confirm
  which executable the matching `.cer` was installed by (InTouch bootstrap vs `haspdinst.exe`).
- **`hasplm.ini` EMS config:** three `emsurl` values (localhost/127.0.0.1/`faro.sentinelcloud.com`)
  — confirm whether the 2027 installer wrote them or haspdinst defaults.
- **`Program Files\FARO Technologies` links:** junction vs symlink (`ls -la` shows symlink style);
  verify target ACLs/creation time to attribute to InTouch setup.
- **Inno `lidarosplugin` component** is deselected in the uninstall key; no files matched — confirm
  whether it is an optional (absent) plugin or renamed component.
- **Sample sizes:** `ProgramFiles` `FARO` added bucket is flagged `truncated=True` in the JSON sample
  list (count 5,229 is complete; only path samples were truncated) — live `find` reaches 4,973 F /
  254 D + root dirs, consistent.
