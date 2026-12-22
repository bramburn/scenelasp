# docs-rea — REA / Zword findings index

FARO SCENE static-analysis workspace. Two installs are covered (see
[`../install-report.md`](../install-report.md)):

| Version | Installed layout | Status |
|---|---|---|
| `2019.0.0.1457` (app `7.3.0.1457`) | `C:\Program Files\FARO\SCENE\` (flat) | analysed 2026-12-22, then uninstalled |
| `2027.0.1.17980` | `C:\Program Files\FARO\SCENE\2027.0.1.17980\` | installation in progress (2026-12-22 23:37 UTC); pre-install baseline snapshot taken |

Conventions for these docs are in [`../AGENTS.md`](../AGENTS.md).

## Documents

| Doc | Subject | Status |
|---|---|---|
| [install-diff-2019.md](install-diff-2019.md) | Before/after machine snapshot diff for SCENE 2019.0.0.1457: 12 new programs, 441 FARO files, registry keys, Sentinel LDK store, failed `haspdinst`/`.v2c` licence step, and what was **not** installed (no kernel driver, no service) | done |
| [hasp-dll-comparison.md](hasp-dll-comparison.md) | Side-by-side of the downloaded `hasp_windows_x64_79264.dll` (2.4 MB, 77 exports → 7 stubs) vs the installed runtime (4.7 MB, 77 distinct exports): size, hashes, exports, imports, sections, version info | done |
| [hasp-emulator-analysis.md](hasp-emulator-analysis.md) | Inside the downloaded emulator DLL: 77 exports collapsing to 7 stubs, VM/packer section layout, and the 22 ordinals `iQLib.dll` actually imports | done |
| [scene-exe-analysis-2019.md](scene-exe-analysis-2019.md) | `SCENE.exe` 2019 static profile (PE layout, 4,514 imports, 454 MFC resources, licence UI strings) and the end-to-end licensing chain `SCENE.exe → iQLib.dll → hasp_windows_x64_79264.dll` | done |

Planned for SCENE 2027.0.1.17980 (tracked in `../AGENTS.md`): install diff, release
exposure, hardening/signing, `SCENE.exe` deep-dive (Zword decompilation now
available), licensing chain, plugin/API inventory, data formats, update/network
strings, and the 2019-vs-2027 version diff.

## Evidence map

| Path | Content |
|---|---|
| `../evidence/raw/snapshot-diff-2019.json` | `tools/snapshot_diff.py` output for the 2019 `before`/`after` snapshots (filesystem, sys dumps, registry, vendor-path probe) |
| `../evidence/raw/baseline-scene-new-before-metadata.txt`, `../evidence/raw/baseline-scene-new-before-vendor-paths.txt` | copies of `metadata.txt` and `vendor_paths_probe.txt` from the pre-2027 baseline snapshot |
| `../evidence/audit-docs-consistency.json` | workspace audit (`../tools/audit_docs.py`): index rows vs files, per-doc header checks, SHA-256 citation resolution |
| `../tools/snapshot.ps1` | PowerShell machine snapshot script (`-Label before|after`, `-Root`, `-InstallerPath`) |
| `../tools/snapshot_diff.py` | offline before/after snapshot differ (fs TSV sets, sys dumps, UTF-16LE `.reg` key/value diff, vendor probe) |
| `../tools/audit_docs.py`, `../tools/verify_doc_hashes.py` | workspace / SHA-256 citation audits |

## External evidence (not committed)

The raw machine snapshots, installers and binaries stay outside the repository:
they are large and contain registry dumps / vendor payloads. Recreate snapshots
with `tools/snapshot.ps1`.

| What | Where |
|---|---|
| 2019 snapshots | `C:\Users\nitr0\install-snapshots\scene2019-2019.0.0.1457\{before,after}\` |
| 2019 installer | `C:\Users\nitr0\Downloads\HASP AND SCENE 2019.0.0.1457_kaps\E1846_SCENE_2019.0.0.1457_wManual_x64_Setup.exe` — 1,426,622,072 B, SHA-256 `7AD84BF23A94AB37CFBC37819BE53014BA642EF39D2C65FE15CCD67F75330081` |
| 2019 downloaded (emulator) DLL | `C:\Users\nitr0\Downloads\HASP AND SCENE 2019.0.0.1457_kaps\hasp_windows_x64_79264.dll` — 2,435,584 B, SHA-256 `C0FED84CDFF3621B36C0C69C5DCF07B1C0ABD74C36D4720AAAFF15349E92DC99` |
| 2019 installed genuine DLL (uninstalled) | was `C:\Program Files\FARO\SCENE\hasp_windows_x64_79264.dll` — 4,695,040 B, SHA-256 `B5465B128FCAFABE66BEB41D31CF0B1EA064C80104A3D1F06220392A939B51A4` |
| Pre-2027 baseline snapshot | `C:\Users\nitr0\install-snapshots\scene-new\before\` — taken 2026-12-22T22:43:55Z, 46 files, 52.5 s, free C: 390,957,862,912 B |
| 2027 installer | `C:\Users\nitr0\Downloads\SCENE_2027.0.1.17980-Offline_Installer.iso` — 13,727,154,176 B (SHA-256 to be recorded by the `after` snapshot) |
| 2027 install dir | `C:\Program Files\FARO\SCENE\2027.0.1.17980\` (installation running at time of writing) |

## Key findings at a glance (2019 baseline)

1. **The downloaded DLL is a HASP key emulator, not the vendor runtime.**
   Same 77 export names as the genuine SafeNet HASP run-time, but every name
   collapses onto just **7 tiny stubs** (`hasp_get_info`, `hasp_login`,
   `hasp_get_rtc`, `hasp_read`, `hasp_login_scope`, plus one shared stub for 65
   `hasp_*` names and one for 52 `HL_*`/`HLM_*`/`sntl_admin_*` names); VM/packer
   sections (`SECTION.3` ≈ 4.2 MB RWX, `tdb` at `0xff00000000`); no version info;
   NX disabled; 2 imports.
2. **The installer did not install the fake DLL.** The installed
   `C:\Program Files\FARO\SCENE\hasp_windows_x64_79264.dll` was the genuine
   SafeNet runtime (4,695,040 B, SHA-256 `B5465B12…939B51A4`, version
   7.60.1.70448, 77 exports → 77 distinct implementations, 142 imports). The
   emulator DLL is meant to *replace* that file after installation.
3. **Licensing is in `iQLib.dll`, not in `SCENE.exe`.** `SCENE.exe` imports 1,892
   symbols from `iQLib.dll` (including `HASP`, `HASPLicenseManager`, `HASPKey`,
   `HASPFeature`, `HASPLicense`, `DlgProductActivation`, `DlgLicenseManager` under
   namespace `iQv7m3p0i1457t0`), and `iQLib.dll` statically imports 22 HASP
   functions **by ordinal** from `hasp_windows_x64_79264.dll`. Five of them match
   the emulator's five bespoke stubs.
4. **No licence was active after the 2019 install.** `haspdinst` 7.90 failed to
   start the `hasplms` service (error 1060), no kernel driver was installed, and
   the bundled 30-day provisional `.v2c` failed with error 33. The vendor XML
   (`FARO_SCENE_79264_2019.0.0.1457.xml`, vendor code `79264`) defines features
   such as `20075 SCENE_BASE_2019.0` and `21075 SCENE_PROCESS_BASE_2019.0`.
