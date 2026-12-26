# evidence/ — tracked analysis evidence

This folder holds the small, reproducible evidence that documents cite. Raw
machine snapshots, installers, DLLs, registry exports and large extraction output
stay **outside** the repo (see root `README.md` and `docs-rea/README.md`).

## Layout

| Path | Content |
|---|---|
| `raw/` | raw tool outputs (JSON, trimmed text) named by workstream, e.g. `hardening-<target>.json`, `imports-<target>.json`, `exports-<target>.json`, `exposure-<target>.json`, `snapshot-diff-<label>.json` |
| `runtime/` | dynamic/runtime evidence if the user authorizes any dynamic work; `runtime/license-patch-2027/` holds the bounded host-launch observation and run-6 structured report for the SCENE 2027 licence patch (screenshots, startup-log/project-stats copies, hashes, disclosure, limitations); `runtime/avx2-gate-2027/` holds the user-supplied NEWSRV01 AVX2 popup screenshot and two user-pasted read-only probe outputs from the Windows Server 2019 host (no FARO binary executed) |
| `*.json` (top level) | REA evidence bundles / summaries that docs reference by name; `audit-docs-consistency.json` is the workspace audit output |

## Rules

- Do not delete or rewrite existing raw captures; add new files/versions instead.
- Keep REA evidence bundles (`--evidence_output <path>`) and their raw summaries
  where the doc cites them; record the REA evidence ID in the doc.
- Never commit: installers, `.exe`/`.dll` binaries, `.reg` hive exports, full
  snapshot trees, dumps, or files containing credentials. `.gitignore` blocks the
  common binary/extensions; check `git status` before committing.
- Naming: lower-kebab, workstream prefix matching the doc (`snapshot-diff-2019.json`,
  `snapshot-diff-2027.json`, `hardening-scene-2027.json`, `lic-ordinals-iqlib.json`).
- JSON evidence is tracked (it is small and reviewable). Raw snapshots remain at
  `C:\Users\nitr0\install-snapshots\…` and are referenced by path in docs.
