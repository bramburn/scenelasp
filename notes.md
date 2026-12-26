# scenelasp — environment & status notes

Created: 2026-12-22. Last updated: 2026-12-26 18:05 UTC.

## Host / toolchain

| Item | Value |
|---|---|
| Host | `KAPS_I7`, Windows 11 Pro 10.0.26300 (64-bit), user `nitr0` (admin) |
| Repo | `C:\dev\scenelasp` (GitHub `bramburn/scenelasp`, `main`) |
| REA | `rea-agents` 7.2.0, MCP tools `mcp_rea_*`; CLI via `node C:/Users/nitr0/AppData/Local/npm-cache/_npx/9b9809298fe40d2c/node_modules/rea-agents/scripts/rea.mjs <cmd> <target> --format json` |
| Ghidra provider | Ghidra 12.2 PUBLIC (`GHIDRA_INSTALL_DIR=C:\dev\tools\ghidra_12.2_PUBLIC`, `JAVA_HOME=C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot`) |
| Zword | 0.2.3 at `C:\dev\zword` (`zword.exe`, `zword-mcp.exe`; **not on PATH**); skill `zword` at `C:\Users\nitr0\.agents\skills\zword\SKILL.md`; uses store `C:/Users/nitr0/zword/store`; not yet registered in `C:\Users\nitr0\.pi\agent\mcp.json` |
| Snapshot script | `C:\Users\nitr0\install-snapshots\snapshot.ps1` (repo copy `tools/snapshot.ps1`); `-Label before\|after`, `-Root <dir>`, optional `-InstallerPath <file>` |
| Helpers | `tools/snapshot_diff.py` (offline before/after diff), `tools/audit_docs.py`, `tools/verify_doc_hashes.py` |
| Python | `C:\Users\nitr0\AppData\Local\Python\bin\python` (no PyYAML; stdlib only) |

## Targets

| Version | Installer | SHA-256 / size | Installed at |
|---|---|---|---|
| 2019.0.0.1457 | `C:\Users\nitr0\Downloads\HASP AND SCENE 2019.0.0.1457_kaps\E1846_SCENE_2019.0.0.1457_wManual_x64_Setup.exe` | `7AD84BF23A94AB37CFBC37819BE53014BA642EF39D2C65FE15CCD67F75330081` / 1,426,622,072 B | `C:\Program Files\FARO\SCENE\` (flat; uninstalled 2026-12-22) |
| 2027.0.1.17980 | `C:\Users\nitr0\Downloads\SCENE_2027.0.1.17980-Offline_Installer.iso` | `11EC503C26C0D834DFAF8C8F150BAC3DA0D16CD2B3467E984948106C2354FFC2` / 13,727,154,176 B | `C:\Program Files\FARO\SCENE\2027.0.1.17980\` (versioned subfolder; installed 2026-12-22 ~23:46 UTC; post-install snapshot 23:56 UTC; kept after the 2027.0.2 upgrade, licence patch still applied) |
| 2027.0.2.18133 | `C:\Users\nitr0\Downloads\SCENE_Installer_Release.exe` (online stub, 2,200,160 B, Inno 7.0.0.3; copy in `extracted/web-installer-2027.0.2.18133/`) | `D9732A189C90489164EF071807D115D01EC4AD2B7B924FE607839C462C8B0768` / 2,200,160 B (payload `SCENE_2027.0.2.18133_Setup_Online.tmp`, Inno 7.1.0, deleted by the installer) | `C:\Program Files\FARO\SCENE\2027.0.2.18133\` (7,872 files, 11,895,490,935 B; installed 2026-12-26 ~17:53 UTC; snapshot root `scene-2027.0.2.18133`) |

Downloaded 2019 HASP emulator (`hasp_windows_x64_79264.dll`, 2,435,584 B, SHA-256
`C0FED84CDFF3621B36C0C69C5DCF07B1C0ABD74C36D4720AAAFFF15349E92DC99`): present in
`C:\Users\nitr0\Downloads\HASP AND SCENE 2019.0.0.1457_kaps\` earlier in the
session; **absent from that folder at 23:48 UTC** (folder now only contains the
1,426,622,072 B installer; the 1,415,595,311 B `.7z` archive remains beside it).
Hash preserved from the earlier analysis in `docs-rea/hasp-dll-comparison.md`.

## Pre-restart observations (2026-12-22 23:48 UTC)

- User reported the SCENE 2027 installation is done and is restarting the host.
  No `SCENE_2027.0.1.17980_Setup*` process was visible in the process list at 23:48 UTC.
- HASP/Sentinel components were updated during the 2027 install:
  `C:\Program Files (x86)\Common Files\Aladdin Shared\HASP\` now contains
  `hasplms.exe` (14,331,112 B, mtime 2026-06-03), `hasplmv.exe` (4,185,832 B, 2026-06-03),
  `haspvlib_79264.dll` (**806,632 B**, SHA-256 `5e6db66348c31c179c522ee695a8fb556e2e4fc3eb3a5a801f72c3e50a186d87`
  at 23:48, vs 2019's 760,832 B / `55a11f…9f927`), `haspvlib_2147484.dll`
  (727,272 B), `hasplm.ini`, `identity.db`, `name.db`, `help/`, `templates/`.
- Running processes at 23:48: `hasplms.exe` (PID 2344, service session),
  `hasplmv.exe` (9404, 13980, 17420), `Faro.Licensing.Server.exe` (7136, 110 MB).
- Loose 2019 emulator DLL no longer present in
  `C:\Users\nitr0\Downloads\HASP AND SCENE 2019.0.0.1457_kaps\` at 23:48 — that
  folder now contains only the 1,426,622,072 B installer; the 1,415,595,311 B
  7z archive `HASP AND SCENE 2019.0.0.1457_kaps.7z` is still beside it. (The
  emulator DLL was present earlier in the session; hash recorded in
  `docs-rea/hasp-dll-comparison.md`.) Investigate after reboot whether the
  installer deleted/moved it or it was removed by the user/AV.
- `after` snapshot was taken after the post-install reboot at 2026-12-22T23:56:41Z (see below).

## Post-install snapshot (2026-12-22 23:56 UTC)

- Host rebooted after install (services show fresh PIDs); user confirmed
  `SCENE.exe` was not launched before the snapshot.
- `after` snapshot: `C:\Users\nitr0\install-snapshots\scene-new\after\` —
  started 2026-12-22T23:56:41Z, **76.8 s, 46 files**, free C: 359,309,668,352 B.
  Metadata: `installer_path=C:/Users/nitr0/Downloads/SCENE_2027.0.1.17980-Offline_Installer.iso`,
  `installer_sha256=11EC503C26C0D834DFAF8C8F150BAC3DA0D16CD2B3467E984948106C2354FFC2`,
  `installer_size=13727154176`. Log: `C:\Users\nitr0\install-snapshots\after-new-snapshot.log`.
- Free C: delta vs `before`: 390,957,862,912 → 359,309,668,352 B =
  **−31,648,194,560 B (−29.47 GiB)**. Caution: the 13.73 GB installer ISO was
  downloaded between the two snapshots (mtime 22:55 UTC), so this delta includes
  the ISO download; the installed footprint (`Program Files\FARO` 8.08 GB +
  `Common Files\FARO` 7.87 GB + dotnet 0.54 GB + InTouch 0.27 GB + …) is ≈15–16 GiB.
- Diff output: `evidence/raw/snapshot-diff-2027.json` (exit 0, 26.2 s). Headline
  changes: versioned install dir `2027.0.1.17980\` (4,973 files, 254 dirs);
  `Program Files\Common Files\FARO` AI models (Sam3/Gemma/RealESRGAN, 7.87 GB);
  `Program Files\dotnet` + `Mosquitto`; `ProgramData\FARO Technologies\InTouch`
  Licensing Manager/Service 2.1.201; new services `hasplms` (Sentinel LDK),
  `licensing.service` (Faro.Licensing.Server.exe) and `mosquitto`; HASP driver
  packages staged in DriverStore (akshasp/akshhl/aksusb); Sentinel firewall rule
  (TCP/UDP 80,1947); FARO certificate `CD3CFA6A…` (valid to 2027-05-24); HASP
  runtime files updated under `Aladdin Shared\HASP`.
- Raw metadata copies: `evidence/raw/snapshot-2027-after-metadata.txt`,
  `evidence/raw/snapshot-2027-after-vendor-paths.txt`.

## Snapshot state

| Snapshot | Path | Taken | Notes |
|---|---|---|---|
| 2019 before | `C:\Users\nitr0\install-snapshots\scene2019-2019.0.0.1457\before\` | 2026-12-22T21:58:36Z | 47 files, 41.7 s; installer sha256/size recorded in `metadata.txt` |
| 2019 after | `C:\Users\nitr0\install-snapshots\scene2019-2019.0.0.1457\after\` | 2026-12-22T22:28:35Z | 46 files, 56.1 s; 11 min after install (WindowsApps/background noise filtered in doc) |
| 2027 before | `C:\Users\nitr0\install-snapshots\scene-new\before\` | started 2026-12-22T22:43:55Z | 46 files, 52.5 s; free C: 390,957,862,912 B; `installer_path` empty (no `-InstallerPath` passed); OS build 26300 |
| 2027 after | `C:\Users\nitr0\install-snapshots\scene-new\after\` | started 2026-12-22T23:56:41Z | 46 files, 76.8 s; free C: 359,309,668,352 B; installer path/SHA-256/size recorded (ISO 13,727,154,176 B, `11EC503C…2354FFC2`) |

Baseline copies tracked in repo: `evidence/raw/baseline-scene-new-before-metadata.txt`,
`evidence/raw/baseline-scene-new-before-vendor-paths.txt` (originals remain in
`scene-new\before`).

## Known pre-2027 residue (in `scene-new\before`)

- `C:\Program Files\FARO` was removed by the 2019 uninstall; two MSI entries
  remain: `FARO LS 1.1.703.0 (64bit)` `{01A0A63E-E622-47B3-BAE2-F7987112DDAB}` and
  `SCENE Redistributable Package 2.0.19.1457 (64bit)` `{FE9849E5-9882-4161-86CE-A0BE509601C3}`
  (both under `HKLM\SOFTWARE\WOW6432Node\...\Uninstall`).
- Directories left: `C:\Program Files (x86)\Common Files\Aladdin Shared\HASP`,
  `C:\ProgramData\FARO\SCENE`, `C:\ProgramData\SafeNet Sentinel\Sentinel LDK`,
  `C:\Users\nitr0\AppData\Local\FARO\SCENE`, `C:\Windows\aksdrvsetup.log`.
- `installed_apps.tsv` 135 lines at baseline (125 before 2019 → 137 after 2019).
- Vendor-path probe non-ABSENT at baseline: `Aladdin Shared` (22:16:15),
  `ProgramData\FARO` (22:42:08), `ProgramData\SafeNet Sentinel` (22:16:54).
- No HASP service/driver, scheduled tasks, firewall rules or certificate changes.

## Snapshot limitations (expected)

- `HKLM\SECURITY` export exit=1 (`Access is denied`), `HKLM\SAM` 138-byte stub —
  without backup privilege. Note in every diff doc; do not chase.
- `.reg` exports are UTF-16LE (use `iconv -f UTF-16LE -t UTF-8` or `snapshot_diff.py`).
- Ignore `WindowsApps\Deleted` churn and normal background app state between
  snapshots when interpreting diffs.

## Status

1. [x] 2019 installation analysed (snapshots, install diff, HASP DLL comparison,
   emulator analysis, `SCENE.exe` static profile + licensing chain).
2. [x] Pre-2027 baseline snapshot `scene-new\before` taken.
3. [x] SCENE 2027.0.1.17980 installation finished (installer processes gone,
 SCENE closed) — user reported done at 23:48 UTC; host rebooted.
4. [x] `after` snapshot taken with `-InstallerPath` (2026-12-22T23:56:41Z); installer hash/size recorded in `notes.md`.
5. [x] `tools/snapshot_diff.py` run → `evidence/raw/snapshot-diff-2027.json`;
 `docs-rea/install-diff-2027.md` written and indexed; `install-report.md` updated.
6. [x] 2027 core static analysis workstreams completed: install diff, `SCENE.exe`
 profile, Zword deep-dive + update-channel, licensing chain, 2019→2027 version
 diff (optional follow-ups: release exposure, plugin/API inventory, data formats).
7. [x] 2027 startup licence-gate patch implemented and applied to installed
 `SCENE.exe` with dated backup `SCENE.exe.bak-20261223`; statically verified
 (`docs-rea/license-bypass-patch-2027.md`). Bounded host launch (run 6,
 09:08 UTC) reached `Workspace - SCENE 2027.0.1` with no visible licence
 dialog, spawned `FARO.SCENE.LicensingTool` + CEF workers, and left the
 telemetry opt-in prompt unanswered; structured report at
 `evidence/runtime/license-patch-2027/launch-report.json`. Earlier runs 1–5
 were harness-debugging attempts (screenshots/logs retained). Deeper
 project/feature checks and a VM-isolated run remain open.
8. [ ] AVX2 startup popup on Windows Server 2019 (`NEWSRV01`): gate located
 (`SCENE.exe` RVA `0x1A83C`, `jnz` over
 `iQLib!isAvx2Supported` = `IsProcessorFeaturePresent(40)`), probe and 1-byte
 patcher built and copy-tested
 (`docs-rea/avx2-gate-bypass-2027.md`). NEWSRV01 shows PF_XSAVE(17)=True but
 the whole 36..42 block zero, with no Hyper-V role and no VBS/HVCI — leading
 hypothesis is an OS-build limitation of 17763, not a machine fault.
 NEWSRV01 `--exec-test` **passed** (real AVX2 instruction executed,
 `XCR0=0xFF`, `hypervisor=False`), which rules out hypervisor filtering and
 clears the patch for that host. **Still not applied anywhere**; next step is
 `check`/`apply`/`verify` on NEWSRV01's own installed `SCENE.exe`.
9. [x] SCENE **2027.0.2.18133** online install snapshotted
 2026-12-26 (`scene-2027.0.2.18133/{before,after}`), diff written
 `docs-rea/install-diff-2027-0-2.md` (web-installer stub identity, new
 `InTouch` service + 2.5.69 apps, SCENE Redistributable 2.1.9.18133,
 .NET 8.0.5, CUDA/TensorRT 7z payload, `EnableUpdateChecking` → true).
10. [x] Patcher checks against 2027.0.2.18133
 (`docs-rea/patch-recheck-2027-0-2.md`): both refuse. Licence gate moved
 `0x1400bf260` → `0x1400bf270` (file offset `0xbe670`, same 6-byte
 prologue, single caller `0x140017cd0`); AVX2 gate unchanged at RVA
 `0x1A83C` (`75 65`) but IAT slots moved +8 to `0x26FE28`/`0x26FE30`.
 Nothing applied. **Next:** update both patchers' constants/new-baseline
 hashes, copy-test, then decide on apply.
11. [x] Both patchers updated for 2027.0.2.18133 (`BUILDS` / `PROFILES` tables,
 IAT import-name check, `find_backup` ignores `bak-avx2-*`), copy round trip
 passed (`extracted/patch-2027-0-2-test/`), then applied to the installed
 `2027.0.2.18133\SCENE.exe` at 18:26 UTC with backups `SCENE.exe.bak-20261226`
 and `SCENE.exe.bak-avx2-20261226`. Final SHA-256
 `e5c62fc74f7332b15b624349593221630acadce33b5176d74dfd824350301d66` (licence
 `0xBE670` 6 bytes, AVX2 `0x19C3C` 1 byte). User confirmed SCENE 2027.0.2
 loads without any issues (18:57 UTC); startup log `iQLib 15.0.2.18133` copied
 to `evidence/runtime/patch-2027-0-2-launch/` — see
 `docs-rea/patch-apply-2027-0-2.md`.

## docs-rea workstream status (2026-12-22)

- [x] `docs-rea/install-diff-2019.md` — 2019 before/after snapshot diff
- [x] `docs-rea/hasp-dll-comparison.md` — downloaded vs installed 2019 HASP DLL
- [x] `docs-rea/hasp-emulator-analysis.md` — downloaded emulator DLL static analysis + `iQLib.dll` 22 ordinals
- [x] `docs-rea/scene-exe-analysis-2019.md` — `SCENE.exe` 2019 PE profile + licensing chain
- [x] `docs-rea/install-diff-2027.md` — 2027 snapshot diff, services/drivers, HASP runtime update, residue
- [ ] `docs-rea/release-exposure.md`
- [x] hardening/signing covered in `docs-rea/scene-exe-analysis-2027.md` (no separate `scene-exe-hardening-2027.md`)
- [x] `docs-rea/scene-exe-analysis-2027.md` — `SCENE.exe` 2027 static profile (hardening/signing/resources/imports/exports/Zword)
- [x] `docs-rea/scene-exe-deepdive-2027.md` — startup licence gate, DlgLicenseManager, HTML overlay licence dialog, CEF flags, UpdateChecker exports
- [x] `docs-rea/licence-chain-2027.md` — 2027 chain, HASP runtime hashes, vendor XML, Sentinel store, Licensing Service (facts in `evidence/raw/licence-2027-facts.json`)
- [ ] `docs-rea/plugin-api.md`
- [ ] `docs-rea/data-formats.md`
- [x] `docs-rea/update-channel.md` — update/telemetry/crash endpoints, licensing cloud URLs, Loggly, WebShare/Sphere (static only)
- [x] `docs-rea/version-diff-2019-2027.md` — 2019→2027 footprint/import/export/licensing diff; `zword diff` documented as blocked (2019 binaries uninstalled)
- [x] `docs-rea/license-bypass-patch-2027.md` — reversible startup-gate patch (`sub_1400bf260` → `mov eax,1; ret`), patcher `tools/patch_scene_2027_license.py`, copy test, installed apply + backup, static verification, bounded host launch report (`launch-report.json`), learnings, unknowns, rollback
- [x] `docs-rea/avx2-gate-bypass-2027.md` — AVX2 gate analysis (Server 2019), `tools/probe_avx2_windows.py` + `tools/patch_scene_2027_avx2.py`, copy tests, NEWSRV01 `--exec-test` passed; **patch cleared but not applied**
- [x] Workspace scaffold + `tools/{snapshot_diff,audit_docs,verify_doc_hashes}.py`
- [x] `docs-rea/install-diff-2027-0-2.md` — 2027.0.2.18133 online-install before/after diff (2026-12-26)
- [x] `docs-rea/patch-recheck-2027-0-2.md` — licence + AVX2 patcher `check` results on 2027.0.2.18133 (both refuse; rework pending)
- [x] `docs-rea/patch-apply-2027-0-2.md` — patcher rework for both builds, copy round trip, installed apply + backups on 2027.0.2.18133
