# Changelog — FARO SCENE / HASP analysis workspace

All times UTC unless noted. Newest entries on top.

## 2026-12-22 23:45 — Workspace aligned with fjdtrion conventions; ready for SCENE 2027 analysis

- Studied `C:\dev\fjdtrion` workspace conventions (AGENTS.md ground rules,
  `install-report.md` top-level summary, `docs-rea/README.md` index + evidence map,
  `evidence/raw/` JSON captures, `notes.md` checklist, `changelog.md`, `tools/audit_docs.py`,
  `tools/verify_doc_hashes.py`) and applied them to `C:\dev\scenelasp`.
- Added root `README.md`, `AGENTS.md`, `install-report.md`, `notes.md`, `changelog.md`,
  `evidence/README.md`, `evidence/raw/` and `evidence/runtime/` scaffolds.
- Renamed docs to lower-kebab topic names and added the required
  target/date/method/evidence/confidence headers + `Unknowns / next probes` sections:
  `docs-rea/install-diff-2019.md`, `hasp-dll-comparison.md`, `hasp-emulator-analysis.md`,
  `scene-exe-analysis-2019.md`. Rewrote `docs-rea/README.md` as an index table +
  evidence map + external-evidence table.
- Added `tools/snapshot_diff.py` (offline before/after snapshot differ: fs TSV sets,
  sys dumps, UTF-16LE `.reg` key/value diff with vendor filter, `vendor_paths_probe.txt`,
  metadata/free-space) and `tools/audit_docs.py`, `tools/verify_doc_hashes.py`.
- Observed the new installer in progress: `SCENE_2027.0.1.17980-Offline_Installer.iso`
  (13,727,154,176 B, mtime 22:55 UTC), setup processes running since ~23:37 UTC,
  install target `C:\Program Files\FARO\SCENE\2027.0.1.17980\` (versioned subfolder),
  `C:\ProgramData\FARO\Freestyle\customize\` created. `after` snapshot deliberately
  not taken while the installer is running; pre-install baseline `scene-new\before`
  remains intact.
- Recorded `evidence/raw/snapshot-diff-2019.json` (tool output for the 2019 pair),
  copied baseline metadata/vendor-probe to `evidence/raw/`, ran the docs audit.
- `.gitignore` updated (`.pi/`, `extracted/`, `artifacts/`, JSON evidence kept tracked).

## 2026-12-22 22:44 — Pre-install baseline snapshot for the next SCENE version

- Ran `snapshot.ps1 -Label before -Root C:/Users/nitr0/install-snapshots/scene-new`
  → exit 0, 46 files, 52.5 s, started 2026-12-22T22:43:55Z, free C: 390,957,862,912 B
  (`metadata.txt`, `vendor_paths_probe.txt`, `snapshot_manifest.tsv`, `fs/`, `sys/`, `reg/`).
- `metadata.txt` installer fields empty (`installer_path/sha256/size`), as no
  installer path was passed for the baseline.
- Uninstall residue documented (see `notes.md`): two MSI entries (`FARO LS`,
  `SCENE Redistributable Package`), leftover `Aladdin Shared\HASP`, `ProgramData\FARO`,
  `SafeNet Sentinel`, `aksdrvsetup.log`.

## 2026-12-22 22:36 — `snapshot.ps1` parameterized; docs commit `a85dddd`

- Added `-Root` (default `C:\Users\nitr0\install-snapshots\scene`) and
  `-InstallerPath` parameters; installer metadata (`installer_path`, `installer_sha256`,
  `installer_size`) computed from the given path. Syntax-checked; copied to
  `tools/snapshot.ps1`; pushed commit `a85dddd`.

## 2026-12-22 21:xx — FARO SCENE 2019 + HASP emulator investigation docs (commit `2fc8eff`)

- Snapshots `scene2019-2019.0.0.1457\{before,after}`; full install diff.
- Genuine vs downloaded `hasp_windows_x64_79264.dll` analysis (77 exports → 77 RVAs vs
  7 stubs; iQLib 22 ordinal imports); `SCENE.exe` static profile (4,514 imports, 454
  resources, 23,520 strings) and licensing chain.
- Wrote `docs-rea/{README,01-install-diff,02-hasp-dll-comparison,03-hasp-emulator-analysis,04-scene-exe-analysis}.md`,
  `.gitignore`, `tools/snapshot.ps1`; created public repo
  https://github.com/bramburn/scenelasp and pushed `2fc8eff`.

## 2026-12-22 — Repository bootstrap

- `git init -b main`, initial `.gitignore` (snapshots/binaries/dumps excluded),
  snapshot script copied into `tools/`.
