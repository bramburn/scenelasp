# AGENTS.md — FARO SCENE / HASP analysis repo

This repo (`C:\dev\scenelasp`) holds the reverse-engineering / static-analysis
workspace for **FARO SCENE** installs (`2019.0.0.1457` baseline, `2027.0.1.17980`
next), the bundled / loose SafeNet HASP runtime and emulator DLLs, and the
licensing chain. Installed products are read-only evidence under
`C:\Program Files\FARO\SCENE\` (2019 flat, 2027 under `2027.0.1.17980\`).

## Ground rules (do not break)

1. **Never modify the installation directory** during analysis. Do not patch,
   replace or delete installed files. Any user-authorized change must be recorded
   with a `.bak-<date>` backup and before/after SHA-256 + byte diffs in `docs-rea/`.
2. **Do not execute** the installer, `SCENE.exe`, `FaroRUS.exe`, `haspdinst.exe`,
   service tools or any DLL from the package — especially not the downloaded
   emulator DLL (untrusted, unspecified imports/VM sections). Never `LoadLibrary`
   it on the host. Static analysis only unless the user explicitly asks for
   dynamic work in an isolated environment.
3. **No network probing** of discovered endpoints (update hosts, activation APIs,
   telemetry). Record the endpoint string/URL and its location; do not contact it.
4. All extraction output goes under `C:\dev\scenelasp\extracted\` or
   `C:\dev\scenelasp\evidence\`; never write elsewhere (the one exception is the
   machine snapshots, which live under `C:\Users\nitr0\install-snapshots\`).
5. Do not delete or rewrite `evidence\` raw captures; add new ones.
6. Do not install third-party packages or tools without asking the user first.
   Available toolchain: REA 7.2.0 (Ghidra 12.2 provider), Zword 0.2.3
   (`C:\dev\zword`), Python 3, PowerShell 5.1, Git Bash.
7. **Snapshots bracket user-run installs**: never take an `after` snapshot while
   the installer or SCENE is still running. Wait for the installer processes to
   exit, let SCENE be closed by the user, then run the `after` snapshot and pass
   `-InstallerPath <installer>` so the installer SHA-256/size are recorded.

## Documentation rule — everything goes in `docs-rea/`

- **Every finding must be documented in `docs-rea/`.** No finding lives only in
  chat output or in a JSON dump.
- One topic per Markdown file, lower-kebab-case, e.g.
  `docs-rea/scene-exe-deepdive-2027.md`. Version-specific files carry the version
  where ambiguity would otherwise arise (`install-diff-2019.md`,
  `install-diff-2027.md`, `scene-exe-analysis-2019.md`, ...).
- Each doc starts with: title, target artifact(s) with SHA-256, date, method/tool
  used, and evidence location.
- Every claim cites its evidence: file path + SHA-256, REA evidence bundle/path
  under `evidence/`, function/address, RVA/offset, export name, or literal string
  with offset.
- Mark confidence: `observed` (read from bytes), `derived` (computed from
  observations), `inferred` (reasoning). Put open questions in an explicit
  **Unknowns / next probes** section.
- Register each new doc in `docs-rea/README.md` (index table: doc, subject,
  status) and add its artifacts to the evidence map.
- Update `changelog.md` (append entry at top) and `notes.md` status checklist
  when a workstream lands.
- Keep `install-report.md` as the top-level install summary; link to `docs-rea/`
  docs instead of duplicating them.
- Before committing, run `python tools/audit_docs.py` and fix index/header/evidence
  problems; run `python tools/verify_doc_hashes.py <doc>` for docs with SHA-256
  citations that should resolve to installed files.

## Snapshot workflow

Script: `C:\Users\nitr0\install-snapshots\snapshot.ps1` (repo copy:
`tools/snapshot.ps1`). It snapshots filesystem listings (`fs\*.tsv`), system dumps
(`sys\*.txt|tsv|csv`), UTF-16LE registry hive exports split per subkey
(`reg\*.reg`, `reg\export_log.txt`), `vendor_paths_probe.txt` and `metadata.txt`.

```powershell
# pre-install (already done for 2027: scene-new\before, 2026-12-22T22:43:55Z)
powershell -ExecutionPolicy Bypass -File C:\Users\nitr0\install-snapshots\snapshot.ps1 `
  -Label before -Root C:\Users\nitr0\install-snapshots\scene-new

# after the installer finishes and SCENE is closed:
powershell -ExecutionPolicy Bypass -File C:\Users\nitr0\install-snapshots\snapshot.ps1 `
  -Label after -Root C:\Users\nitr0\install-snapshots\scene-new `
  -InstallerPath "C:\Users\nitr0\Downloads\SCENE_2027.0.1.17980-Offline_Installer.iso"

# offline diff (JSON evidence + text summary):
python tools\snapshot_diff.py --root C:\Users\nitr0\install-snapshots\scene-new `
  --json-out evidence\raw\snapshot-diff-2027.json
```

- Default `-Root` in the parent copy of `snapshot.ps1` is
  `C:\Users\nitr0\install-snapshots\scene`; always pass `-Root` explicitly.
- The 2019 pair is `C:\Users\nitr0\install-snapshots\scene2019-2019.0.0.1457\{before,after}\`.
- Snapshot root name for 2027 is still `scene-new`; it holds `before\` only until
  the install completes. Do not delete or edit `before\`.
- `HKLM\SECURITY` / `HKLM\SAM` exports fail without backup privilege — expected;
  note it in the diff doc, don't chase it.
- Registry `.reg` exports are UTF-16LE; search with `iconv -f UTF-16LE -t UTF-8`
  or `tools/snapshot_diff.py`.

## REA usage in this repo

REA (`rea-agents` 7.2.0) is available as `mcp_rea_*` MCP tools and via CLI:

```bash
REA="C:/Users/nitr0/AppData/Local/npm-cache/_npx/9b9809298fe40d2c/node_modules/rea-agents/scripts/rea.mjs"
node "$REA" <command> "<C:/path/with/forward/slashes>" --format json
```

- Provider: **Ghidra 12.2** (`GHIDRA_INSTALL_DIR`, `JAVA_HOME` user vars).
- `--detail summary` requires `--evidence_output <path>`; write bundles under
  `evidence/` and raw captures under `evidence/raw/`.
- Save evidence IDs immediately: closing the Ghidra session resets the REA
  registry, so prefixes recorded in old docs may not be re-exportable.
- `close_binary` when done; keep REA calls sequential (one provider/session).
- For big binaries (previous `SCENE.exe` 9 MB MFC, `iQLib.dll` 42 MB), Ghidra
  auto-analysis can exceed the client window. Prefer Zword for decompilation and
  keep REA for pure-parser evidence (`inspect_binary_hardening`,
  `inspect_pe_imports`, `inspect_native_exports`, `inspect_pe_resources`,
  `inspect_artifact`, `audit_release_exposure`, `inspect_sqlite_database`, ...).

## Zword usage in this repo

Zword 0.2.3 lives at `C:\dev\zword` (`zword.exe` CLI, `zword-mcp.exe` MCP server).
It is **not on PATH**; call by absolute path. Full instructions are in the
`zword` skill (`C:\Users\nitr0\.agents\skills\zword\SKILL.md`).

```bash
ZW=/c/dev/zword/zword.exe
ZS=/c/Users/nitr0/zword/store          # absolute, shared across calls and MCP
"$ZW" decompile "C:/path/app.exe" "0x140001000" --store "$ZS" --text
"$ZW" find-string "C:/path/app.exe" "ID_LICENSE_MANAGER" --store "$ZS"
"$ZW" diff "C:/path/old.exe" "C:/path/new.exe" --store "$ZS"
```

- Use Zword for: `SCENE.exe` / `iQLib.dll` decompilation, string→code xrefs,
  `callers`/`callees`, `sweep-export`, `diff` between 2019 and 2027 binaries.
- Cold-binary answers may return `status: "preparing"` → rerun or pass
  `--budget-ms 60000`. `partial` never proves absence.
- The MCP server is not registered in Pi's `mcp.json` yet; CLI works without it.
  If registered, use a dedicated import root containing only sample copies (never
  the install directory or repo root).

## Current work queue

### 2019 baseline (done)

- [x] Before/after machine snapshots `scene2019-2019.0.0.1457`
- [x] Install diff (`docs-rea/install-diff-2019.md`)
- [x] Genuine vs downloaded HASP DLL comparison (`docs-rea/hasp-dll-comparison.md`)
- [x] Emulator DLL static analysis + `iQLib.dll` ordinal imports (`docs-rea/hasp-emulator-analysis.md`)
- [x] `SCENE.exe` static profile + licensing chain (`docs-rea/scene-exe-analysis-2019.md`)
- [x] Pre-2027 baseline snapshot `scene-new\before` (2026-12-22T22:43:55Z)
- [x] Workspace scaffold aligned with the fjdtrion conventions (README,
  AGENTS, install-report, notes, changelog, evidence map, audit/diff tools)

### SCENE 2027.0.1.17980 (installed 2026-12-22 ~23:46 UTC; core static analysis complete)

- [x] Confirm installation finished (`SCENE_2027.0.1.17980_Setu*` processes gone,
  SCENE closed by user) and record installer hash/size via `-InstallerPath`
- [x] Run `after` snapshot (`scene-new\after`), verify metadata + file count
- [x] `tools/snapshot_diff.py` → `evidence/raw/snapshot-diff-2027.json`;
  write `docs-rea/install-diff-2027.md`; update `install-report.md` + index
- [ ] Inventory + release exposure: REA `inspect_artifact` on
  `C:\Program Files\FARO\SCENE\2027.0.1.17980` (or install root) and
  `audit_release_exposure` → `evidence/`; write `docs-rea/release-exposure.md`
  (PDB paths, build-path leaks, shipped debug artefacts, credentials)
- [x] Hardening / signing / PE tables for `SCENE.exe` and key DLLs
  (`inspect_binary_hardening`, `inspect_pe_imports`, `inspect_native_exports`,
  `inspect_pe_resources`, load config, overlay) → `docs-rea/scene-exe-analysis-2027.md`
- [x] Licensing chain 2027: installed vs loose HASP DLL hashes/exports, vendor XML
  features (`FARO_SCENE_79264_*.xml`), `iQLib.dll` HASP ordinal imports,
  Sentinel LDK store/drivers/service state, licence UI strings
- [x] `SCENE.exe` + `iQLib.dll` deep-dive with Zword: licence handlers,
  activation dialogs, command-line switches, CEF flags, embedded URLs
  → `docs-rea/scene-exe-deepdive-2027.md`
- [x] Version diff 2019 → 2027: file add/remove, SHA-256 changes, new/removed
  DLLs, `zword diff` on changed binaries → `docs-rea/version-diff-2019-2027.md`
- [ ] Plugin / API inventory (`*Plugin.dll`, `FARO.*.dll`, `FARO.*` exports)
  → `docs-rea/plugin-api.md`
- [ ] Data formats / config dirs (`Apps\`, `CCSData\`, `EnvironmentMaps\`,
  `Autodesk\`, registry/AppData config) → `docs-rea/data-formats.md`
- [x] Update channel / network strings (URLs/hosts/telemetry; static only)
  → `docs-rea/update-channel.md`
- [x] Offline startup licence-gate patch review/apply/verify: reversible
 6-byte patch at `sub_1400bf260` (`SCENE.exe` RVA `0xBF260`, file offset
 `0xBE660`), dated backup `SCENE.exe.bak-20261223`, copy/installed reports,
 bounded host launch report (main workspace, no visible licence dialog),
 learnings/unknowns/rollback → `docs-rea/license-bypass-patch-2027.md`
 (`iQLib.dll` not patched)
- [x] Update index/notes/changelog, run `python tools/audit_docs.py` and
  `python tools/verify_doc_hashes.py <doc>`, commit and push

## Blocker rule

If a workstream needs a tool that is not installed, a file that cannot be read
(locked, deleted, access denied), or any target execution / network access /
install-dir write, stop and report to the user instead of working around it.
