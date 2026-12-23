# Runtime evidence — SCENE 2027 licence-gate patch (bounded host launch)

- Date: 2026-12-23 (UTC).
- Target: `C:/Program Files/FARO/SCENE/2027.0.1.17980/SCENE.exe`,
 patched SHA-256
 `6e0764fe4903570cc1ef84b79c5bd5331c8b04f6c5da86a9bbe2660d3eab1ece`
 (baseline backup `SCENE.exe.bak-20261223`, SHA-256
 `e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf`).
- Method: bounded host launch of the patched installed `SCENE.exe` using
 `tools/verify_scene_launch.ps1 -WaitSeconds 10` on 2026-12-23 at
 09:08:12–09:08:24 UTC (run 6, successful harness run).
- Confidence: **observed** for process/window names, screenshot contents,
 files, hashes and timestamps in `launch-report.json`; **derived** for the
 conclusion that the startup licence gate was bypassed and the main workspace
 loaded; **unknown** for later feature/plugin licence checks, opened-project
 behaviour, network activity, and whether the skipped stack callback wrappers
 have any observable side effect.

## Host-execution disclosure

The user explicitly authorised executing the patched copy in this session if
safe/isolated. The final run was a **bounded host launch** (10 s observation,
then forced termination of the tracked process tree), not a VM/network
isolated environment. The FARO Customer Experience Improvement Program (CEIP)
prompt appeared; it was **not answered/clicked**, and no upload, WebShare or
network request was initiated by the analysis tools. Host side effects
observed: `%LOCALAPPDATA%\Temp\SCENELogs\` startup log(s),
`%LOCALAPPDATA%\FARO\SCENE\Data\projectStats.fsd`, and an empty `AutoSaves\`
directory. The patcher commands (`check`/`apply`/`verify`/`restore`) never
launch `SCENE.exe`.

## Final run (run 6) — `launch-report.json`

`evidence/runtime/license-patch-2027/launch-report.json` (3,201 B, SHA-256
`03dae240569908fc5924943756dfb932d9d8481b14c4d347d7251e8d607d88bd`) records:

- `started_utc` `2026-12-23T09:08:12.3591634Z`, `observed_utc`
 `2026-12-23T09:08:22.7194884Z`, `wait_seconds` 10, launched PID 2548;
 `exited_during_wait: false`.
- Main window: handle `1771168`, title
 `Workspace - SCENE 2027.0.1`, responsive.
- Processes observed: `SCENE` (PID 2548), `FARO.SCENE.LicensingTool`
 (PID 13364), and six `libcef_process` workers (PIDs 408, 8436, 9288, 10096,
 11132, 12156), all responding. **No licence dialog window or
 `StartupLicenseGate` dialog was observed in the capture.**
- Screenshot (`screenshot-main-window.png`, 119,869 B, SHA-256
 `e8ad40b11e73e8b3a8118f15ae08c888d710e6cfb2bcd7e68f68907b83bbf941`): main
 ribbon (`Manage project`, `Import and process`, `Register and align`,
 `Optimize and build`, `Explore and export`) with a modal **FARO Customer
 Experience Improvement Program** prompt (Yes/No not clicked). Desktop capture
 (`screenshot-desktop.png`, 293,172 B, SHA-256
 `092348766659659c744e3c54aaa8b12cbd22e2d254a0af973f70b6cc30c11a76`).
- Startup log captured: `SCENE_261223_090813_2548.log` (42 B, copied as
 `scene-startup-log-261223-090813-2548.txt`, SHA-256
 `f384f6e90e10a5697a4359c3a0e677009e1e88a03c02e6cf05da877815bab967`):
 `iQscene Statistics` / `"iQLib" 15.0.1.17980`.
- Cleanup: tracked PIDs 13364, 408, 8436, 9288, 10096, 11132, 12156, 2548
 were force-stopped. One late `libcef_process` (PID 14728) was still listed
 in the report snapshot; a post-run `tasklist` check found **no** `SCENE` or
 `libcef_process` running. A second post-run check at 09:08–09:10 UTC also
 found none.

## Artifacts

| Artifact | Size | SHA-256 | Content |
|---|---|---|---|
| `launch-report.json` | 3,201 B | `03dae240569908fc5924943756dfb932d9d8481b14c4d347d7251e8d607d88bd` | Structured run 6 report (processes, window, logs, cleanup). |
| `screenshot-main-window.png` | 119,869 B | `e8ad40b11e73e8b3a8118f15ae08c888d710e6cfb2bcd7e68f68907b83bbf941` | Main workspace window, CEIP prompt visible, no licence dialog. |
| `screenshot-desktop.png` | 293,172 B | `092348766659659c744e3c54aaa8b12cbd22e2d254a0af973f70b6cc30c11a76` | Full primary-screen capture at run 6 observation. |
| `scene-startup-log-261223-090813-2548.txt` | 42 B | `f384f6e90e10a5697a4359c3a0e677009e1e88a03c02e6cf05da877815bab967` | Copy of run 6 `%TEMP%\SCENELogs\SCENE_261223_090813_2548.log`. |
| `scene-startup-log-261223-090114-7096.txt` | 42 B | `f384f6e90e10a5697a4359c3a0e677009e1e88a03c02e6cf05da877815bab967` | Copy of run 2 startup log (same 42-byte contents). |
| `scene-startup-log-261223-085720-16484.txt` | 42 B | `f384f6e90e10a5697a4359c3a0e677009e1e88a03c02e6cf05da877815bab967` | Copy of run 1 startup log (same 42-byte contents). |
| `projectStats-261223.txt` | 227 B | `3e8632200eccdd5d1e4c8408b4f759e973617ff2d2fe16e0853ce67e59905012` | Copy of `%LOCALAPPDATA%\FARO\SCENE\Data\projectStats.fsd` (`<Root version="15.0.1.17980" format="0">`). |
| `launch-progress.log`, `launch-run*.log` | various | see local files | Harness progress/console captures; `*.log` is gitignored. |

## Earlier harness attempts (context)

Runs 1–5 (08:57–09:06 UTC) launched the patched binary and produced
screenshots/logs, but the first harness version hung in UIA or
`ConvertTo-Json` before writing the structured report and was force-terminated.
The harness was fixed (UIA disabled, manual JSON writer, bounded force-cleanup)
and run 6 at 09:08 UTC completed and wrote `launch-report.json`. Run 2's
startup log and the earlier run 1 log are retained above for completeness;
their screenshots were overwritten by run 6.

## Limitations / next probes

- The capture proves startup reaches the main workspace with no visible
  licence dialog within 10 s and no `StartupLicenseGate` dialog; it does not
  test loading a project, scanning, or commercial feature-level licence checks
  in `iQLib.dll`/plugins.
- The host run was bounded but not VM/network-isolated; no network monitoring
  was captured. The CEIP prompt was left unanswered; WebShare/Sphere XG online
  flows were not used.
- Confirm feature-level checks on an isolated/disposable host if deeper
  offline use is needed. Do not repeat host execution unnecessarily.
