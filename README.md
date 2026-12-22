# scenelasp

Static analysis and reverse-engineering workspace for **FARO SCENE** installs
(`2019.0.0.1457` baseline, `2027.0.1.17980` next), the bundled / loose **HASP**
runtime and emulator DLLs, and the licensing chain.

The installed product (read-only evidence) lives at
`C:\Program Files\FARO\SCENE` (2019 was flat; 2027 installs into a versioned
subfolder `2027.0.1.17980`). This repository holds findings, evidence bundles and
helper scripts — **not** the installers, extracted payloads, vendor binaries or
machine snapshots.

## Start here

| Document | Purpose |
|---|---|
| [install-report.md](install-report.md) | Install footprint, binaries, hardening/exposure summary, licensing state, next steps |
| [docs-rea/README.md](docs-rea/README.md) | Index of deep-dives, evidence map, external evidence locations |
| [AGENTS.md](AGENTS.md) | Ground rules, documentation conventions, REA/Zword usage, current work queue |
| [changelog.md](changelog.md) | Dated work log (newest first) |
| [notes.md](notes.md) | Environment, targets, snapshot state, status checklist |

## Versions covered

| Version | Installer | Status |
|---|---|---|
| `2019.0.0.1457` (app `7.3.0.1457`) | `E1846_SCENE_2019.0.0.1457_wManual_x64_Setup.exe` — 1,426,622,072 B, SHA-256 `7AD84BF23A94AB37CFBC37819BE53014BA642EF39D2C65FE15CCD67F75330081` | analysed 2026-12-22; uninstalled |
| `2027.0.1.17980` | `SCENE_2027.0.1.17980-Offline_Installer.iso` — 13,727,154,176 B (SHA-256 to record with the `after` snapshot) | installation in progress; pre-install baseline snapshot taken |

## Layout

- `docs-rea/` — one topic per Markdown file; every claim cites evidence
- `evidence/` — tracked JSON evidence and raw captures (snapshots/blobs stay outside)
- `tools/` — snapshot, diff and audit helpers
- `C:\Users\nitr0\install-snapshots\` — full before/after machine snapshots
  (outside the repo; regenerate with `tools/snapshot.ps1`)

## Reproducing the 2019 diff / the 2027 analysis

```powershell
# machine snapshot (user runs the installer between before/after)
powershell -ExecutionPolicy Bypass -File C:\Users\nitr0\install-snapshots\snapshot.ps1 `
  -Label before -Root C:\Users\nitr0\install-snapshots\scene-new

# after the installer has finished and SCENE is closed:
powershell -ExecutionPolicy Bypass -File C:\Users\nitr0\install-snapshots\snapshot.ps1 `
  -Label after -Root C:\Users\nitr0\install-snapshots\scene-new `
  -InstallerPath "C:\Users\nitr0\Downloads\SCENE_2027.0.1.17980-Offline_Installer.iso"

# offline diff + docs/evidence audits
python tools\snapshot_diff.py --root C:\Users\nitr0\install-snapshots\scene-new `
  --json-out evidence\raw\snapshot-diff-2027.json
python tools\audit_docs.py
```

Full workflow, conventions and the pending work queue are in [AGENTS.md](AGENTS.md).
