# docs-rea — REA / Zword findings index

FARO SCENE static-analysis workspace. Three installs are covered (see
[`../install-report.md`](../install-report.md)):

| Version | Installed layout | Status |
|---|---|---|
| `2019.0.0.1457` (app `7.3.0.1457`) | `C:\Program Files\FARO\SCENE\` (flat) | analysed 2026-12-22, then uninstalled |
| `2027.0.1.17980` | `C:\Program Files\FARO\SCENE\2027.0.1.17980\` | installed 2026-12-22 ~23:46 UTC; post-install snapshot 23:56:41 UTC; static analysis complete |
| `2027.0.2.18133` | `C:\Program Files\FARO\SCENE\2027.0.2.18133\` (2027.0.1 tree kept) | installed 2026-12-26 ~17:53 UTC by the online installer; before/after snapshot 17:31:19Z / 17:54:14Z (`scene-2027.0.2.18133`); install diff done; patchers updated + copy-tested + applied 18:26 UTC; user confirmed SCENE 2027.0.2 loads without issues 18:57 UTC |

Conventions for these docs are in [`../AGENTS.md`](../AGENTS.md).

## Documents

| Doc | Subject | Status |
|---|---|---|
| [install-diff-2019.md](install-diff-2019.md) | Before/after machine snapshot diff for SCENE 2019.0.0.1457: 12 new programs, 441 FARO files, registry keys, Sentinel LDK store, failed `haspdinst`/`.v2c` licence step, and what was **not** installed (no kernel driver, no service) | done |
| [hasp-dll-comparison.md](hasp-dll-comparison.md) | Side-by-side of the downloaded `hasp_windows_x64_79264.dll` (2.4 MB, 77 exports → 7 stubs) vs the installed runtime (4.7 MB, 77 distinct exports): size, hashes, exports, imports, sections, version info | done |
| [hasp-emulator-analysis.md](hasp-emulator-analysis.md) | Inside the downloaded emulator DLL: 77 exports collapsing to 7 stubs, VM/packer section layout, and the 22 ordinals `iQLib.dll` actually imports | done |
| [scene-exe-analysis-2019.md](scene-exe-analysis-2019.md) | `SCENE.exe` 2019 static profile (PE layout, 4,514 imports, 454 MFC resources, licence UI strings) and the end-to-end licensing chain `SCENE.exe → iQLib.dll → hasp_windows_x64_79264.dll` | done |
| [install-diff-2027.md](install-diff-2027.md) | Before/after machine snapshot diff for SCENE 2027.0.1.17980: versioned install dir, Common Files AI models, services/drivers (Sentinel LDK, FARO Licensing Service, Mosquitto), registry, firewall/certificate, HASP runtime update, ProgramData/user data and 2019 residue | done |
| [scene-exe-analysis-2027.md](scene-exe-analysis-2027.md) | `SCENE.exe` 2027 static profile: PE layout/hardening/signing (Authenticode, ASLR on), 445 resources, 40 imported DLLs, 537 exports, Zword strings/sweep and 2019-vs-2027 comparison | done |
| [licence-chain-2027.md](licence-chain-2027.md) | 2027 licensing chain: no static HASP imports in `SCENE.exe`/`iQLib.dll`; `iQLib` → `Faro.Licensing.Standalone.dll`; updated Sentinel LDK runtimes, unchanged vendor XML, Sentinel store/driver packages, InTouch Licensing Service and Repository hash matches | done |
| [scene-exe-deepdive-2027.md](scene-exe-deepdive-2027.md) | `SCENE.exe` 2027 Zword deep-dive: startup licence gate (`0x1400bf260`), classic check / `DlgLicenseManager` (`0x140031ab0`), HTML overlay licence dialog (`0x1400b1eb0`), `-forceSceneSeatLicense`, CEF flags (`0x1400eff60`/`0x1400f1280`), UpdateChecker exports | done |
| [update-channel.md](update-channel.md) | 2027 update/telemetry/network strings and config endpoints: `newVersions.json`, `sendUsageData.json`, crash/Sentry, Loggly, licensing cloud URLs, WebShare/Sphere assets; static only | done |
| [version-diff-2019-2027.md](version-diff-2019-2027.md) | 2019 → 2027 version diff: filesystem footprint (common/added/removed/size-changed), removed/added modules, import/export changes for `SCENE.exe`/`iQLib.dll`, licensing/runtime deltas, and `zword diff` limitation/unknowns | done |
| [license-bypass-patch-2027.md](license-bypass-patch-2027.md) | Reversible startup licence-gate patch for `SCENE.exe` 2027 (`sub_1400bf260` → `mov eax,1; ret`), pure-stdlib patcher (`tools/patch_scene_2027_license.py`), copy test, installed apply with dated backup, static verification, bounded host launch report (main workspace open, telemetry prompt, no visible licence dialog), learnings/unknowns/rollback; deeper project/feature checks and VM-isolated run remain Unknown | applied |
| [avx2-gate-bypass-2027.md](avx2-gate-bypass-2027.md) | AVX2 startup popup on Windows Server 2019: gate traced to `SCENE.exe` `0x14001A83C` (`jnz`) over `iQLib!isAvx2Supported` = `IsProcessorFeaturePresent(40)`; NEWSRV01 probe shows PF 17 True but the whole 36..42 block zero with no Hyper-V/VBS; read-only+isolated probe `tools/probe_avx2_windows.py` (positive and ud2 negative self-test) and 1-byte patcher `tools/patch_scene_2027_avx2.py` (copy-tested on vendor and licence-patched images); **not applied** — NEWSRV01 `--exec-test` passed (AVX2 executed, `XCR0=0xFF`, `hypervisor=False`), cleared for that host | cleared |
| [install-diff-2027-0-2.md](install-diff-2027-0-2.md) | Before/after machine snapshot diff for the online install of SCENE 2027.0.2.18133: 2.2 MB web-installer stub identity, downloaded payload name, new `InTouch` service + 2.5.69 app set, SCENE Redistributable 2.1.9.18133, .NET 8.0.5, CUDA/TensorRT 7z payload, `EnableUpdateChecking` flip, registry/shortcut re-point to the new versioned dir | done |
| [patch-recheck-2027-0-2.md](patch-recheck-2027-0-2.md) | `patch_scene_2027_license.py` and `patch_scene_2027_avx2.py` `check` runs against 2027.0.2.18133: both refuse (new baseline hash; licence gate moved `0x1400bf260`→`0x1400bf270` / offset `0xbe670` with same prologue; AVX2 gate unchanged at RVA `0x1A83C` but IAT slots shifted +8 to `0x26FE28`/`0x26FE30`), required constants and in-memory candidate hashes; nothing applied | checked |
| [patch-apply-2027-0-2.md](patch-apply-2027-0-2.md) | Multi-build patcher rework (`BUILDS` / `PROFILES` + IAT import-name resolution), copy round trip, and installed apply on 2027.0.2.18133: licence gate `0xBE670` six bytes `48895c240844`→`b801000000c3`, AVX2 `0x19C3C` `75`→`EB`, hashes `cd10349a…`→`6f067e03…`→`e5c62fc7…`, backups `SCENE.exe.bak-20261226` / `SCENE.exe.bak-avx2-20261226`, rollback, runtime launch still unknown | applied |

All planned SCENE 2027.0.1.17980 documents (install diff, `SCENE.exe` profile,
deep-dive, licensing chain, update/network strings, 2019→2027 version diff,
licence-bypass patch) are indexed above. Remaining optional workstreams tracked
in `../AGENTS.md`: release exposure, plugin/API inventory and data formats.

## Evidence map

| Path | Content |
|---|---|
| `../evidence/raw/snapshot-diff-2019.json` | `tools/snapshot_diff.py` output for the 2019 `before`/`after` snapshots (filesystem, sys dumps, registry, vendor-path probe) |
| `../evidence/raw/snapshot-diff-2027.json` | `tools/snapshot_diff.py` output for the 2027 `before`/`after` snapshots (`scene-new`) |
| `../evidence/raw/snapshot-diff-2027-0-2.json`, `../evidence/raw/snapshot-diff-2027-0-2.txt` | `tools/snapshot_diff.py` output (JSON + text summary) for the 2027.0.2.18133 online-install `before`/`after` snapshots (`scene-2027.0.2.18133`) |
| `../evidence/raw/license-check-2027-0-2.json`, `../evidence/raw/avx2-check-2027-0-2.json` | raw `check` reports of the licence-gate and AVX2-gate patchers against `2027.0.2.18133\SCENE.exe` (both refuse the build) |
| `../evidence/raw/patch-recheck-2027-0-2.json` | consolidated patcher re-check facts: gate addresses/offsets, IAT thunk decode, candidate in-memory hashes |
| `../evidence/raw/license-patch-2027-0-2-*.json` | licence-gate patcher copy-test / round-trip / installed apply + verify reports for 2027.0.2.18133 (`test-copy`, `test-copy-verify`, `test-copy-restore`, `installed`, `installed-verify`) |
| `../evidence/raw/avx2-patch-2027-0-2-*.json` | AVX2-gate patcher copy-test / round-trip / installed apply + verify reports for 2027.0.2.18133 (`test-copy`, `test-copy-verify`, `test-copy-restore`, `installed`, `installed-verify`) |
| `../evidence/runtime/patch-2027-0-2-launch/` | 2027.0.2.18133 startup logs (`SCENE_261226_185732_22032.log` names `iQLib 15.0.2.18133`) + README recording the user-reported clean launch with both patches applied |
| `../extracted/patch-2027-0-2-test/` | copy-test directory (restored to vendor baseline after the round trip) with its two backups |
| `../extracted/web-installer-2027.0.2.18133/SCENE_Installer_Release.exe` | retained copy of the 2.2 MB web-installer stub (SHA-256 `D9732A18…C8B0768`) |
| `../evidence/raw/network-strings-2027.json` | Static URL/host/network-string scan of the 2027 install tree (1,037 hits, 255 URLs, 157 hosts; no network access) |
| `../evidence/raw/zword-scene-2027-*.json`, `../evidence/raw/zword-scene-2027-decompile-*.txt` | Zword `inspect`, string hits, sweep and licence/update/CEF handler decompilation evidence for `SCENE.exe` |
| `../evidence/raw/baseline-scene-new-before-metadata.txt`, `../evidence/raw/baseline-scene-new-before-vendor-paths.txt` | copies of `metadata.txt` and `vendor_paths_probe.txt` from the pre-2027 baseline snapshot |
| `../evidence/raw/licence-2027-facts.json` | Complete static licensing-chain facts for 2027: target hashes/PE tables, HASP DLL comparison, vendor XML, DriverStore, Sentinel LDK store, InTouch Repository matches |
| `../evidence/rea-2027/` | Saved REA/Zword JSON evidence for `SCENE.exe`/`iQLib.dll` hardening, imports, resources, load config, overlay, certificates and PE/PDB inspect |
| `../evidence/audit-docs-consistency.json` | workspace audit (`../tools/audit_docs.py`): index rows vs files, per-doc header checks, SHA-256 citation resolution |
| `../tools/snapshot.ps1` | PowerShell machine snapshot script (`-Label before|after`, `-Root`, `-InstallerPath`) |
| `../tools/snapshot_diff.py` | offline before/after snapshot differ (fs TSV sets, sys dumps, UTF-16LE `.reg` key/value diff, vendor probe) |
| `../tools/audit_docs.py`, `../tools/verify_doc_hashes.py` | workspace / SHA-256 citation audits |
| `../tools/patch_scene_2027_license.py` | pure-stdlib reversible `SCENE.exe` 2027 startup licence-gate patcher (`check`/`apply`/`verify`/`restore`) |
| `../tools/patch_scene_2027_avx2.py` | pure-stdlib reversible 1-byte AVX2-gate patcher (`jnz`→`jmp` at RVA `0x1A83C`), signature-based build matching, `check`/`apply`/`verify`/`restore` |
| `../tools/probe_avx2_windows.py` | read-only Windows AVX2/OS-feature probe (all 64 PF indices, `KUSER_SHARED_DATA` bytes, virtualization registry hints) with opt-in isolated `--exec-test` (CPUID/XGETBV/real AVX2 instruction in a child process) |
| `../evidence/raw/zword-scene-2027-avx-findstring.json`, `../evidence/raw/zword-scene-2027-avx-xrefs.json`, `../evidence/raw/zword-scene-2027-avx-instructions-gate.json` | AVX2 dialog string → single xref, single import-slot call site, and the gate instruction bytes |
| `../evidence/raw/zword-iqlib-2027-isAvx2Supported.txt` | `iQLib!isAvx2Supported` decompilation: `IsProcessorFeaturePresent(40)` only |
| `../evidence/raw/avx2-probe-kaps-i7-selftest.json` | probe self-test on the analysis host: PF/KUSD agreement, CPUID/XGETBV, AVX2 stub executed |
| `../evidence/raw/avx2-patch-2027-test-copy.json`, `../evidence/raw/avx2-patch-2027-test-copy-verify.json`, `../evidence/raw/avx2-patch-2027-test-vendor.json` | AVX2 patcher copy-test apply/verify reports (1-byte diff) on the licence-patched and vendor images |
| `../evidence/runtime/avx2-gate-2027/newsrv01-avx2-popup.png` | user-supplied screenshot of the SCENE AVX2 error dialog on NEWSRV01 |
| `../evidence/runtime/avx2-gate-2027/newsrv01-probe-readonly.txt`, `../evidence/runtime/avx2-gate-2027/newsrv01-probe-readonly-v2.txt` | user-pasted NEWSRV01 probe output (run 1, and run 2 with virtualization hints) |
| `../evidence/runtime/avx2-gate-2027/newsrv01-probe-exectest.txt` | user-pasted NEWSRV01 `--exec-test` output: AVX2 instruction executed, `XCR0=0xFF`, `hypervisor=False` — clears the patch for that host |
| `../evidence/raw/license-patch-2027-test-copy.json` | copy-only dry-run apply report (backup, before/after SHA-256, 6-byte diff) |
| `../evidence/raw/license-patch-2027-installed.json` | installed-tree apply report (dated backup, baseline→patched SHA-256, diff) |
| `../evidence/raw/license-patch-2027-installed-verify.json` | installed-tree verify report (`PASS`, reverted SHA-256 equals baseline) |
| `../extracted/license-patch-2027/SCENE.exe`, `../extracted/license-patch-2027/SCENE.exe.bak-20261223` | copy test target (restored to baseline) and its dated baseline backup |
| `../tools/verify_scene_launch.ps1` | bounded host launch/screenshot/report harness (run 6 completed; UIA omitted and manual JSON writer; earlier attempts 1–5 hung before report) |
| `../evidence/runtime/license-patch-2027/launch-report.json` | run 6 structured report: process/window snapshot, screenshot paths/rect, log tail, cleanup; SHA-256 `03dae240…88bd` |
| `../evidence/runtime/license-patch-2027/README.md` | runtime observation record: host-launch disclosure, run 6 facts, artifacts/hashes, limitations and next probes |
| `../evidence/runtime/license-patch-2027/screenshot-main-window.png`, `../evidence/runtime/license-patch-2027/screenshot-desktop.png` | run 6 screenshots showing `Workspace - SCENE 2027.0.1` main window, telemetry prompt, no visible licence dialog |
| `../evidence/runtime/license-patch-2027/scene-startup-log-261223-*.txt`, `../evidence/runtime/license-patch-2027/projectStats-261223.txt` | copies of run 1/2/6 startup logs and `projectStats.fsd` (hashes in runtime README) |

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
| 2027 installer | `C:\Users\nitr0\Downloads\SCENE_2027.0.1.17980-Offline_Installer.iso` — 13,727,154,176 B, SHA-256 `11EC503C26C0D834DFAF8C8F150BAC3DA0D16CD2B3467E984948106C2354FFC2` |
| 2027 install dir | `C:\Program Files\FARO\SCENE\2027.0.1.17980\` — 4,973 files, 254 dirs, 8,075,917,032 B (versioned subfolder) |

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
