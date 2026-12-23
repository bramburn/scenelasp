# Runtime evidence — SCENE 2027 licence-gate patch (host launch, partial)

- Date: 2026-12-23.
- Target: `C:/Program Files/FARO/SCENE/2027.0.1.17980/SCENE.exe`,
  patched SHA-256
  `6e0764fe4903570cc1ef84b79c5bd5331c8b04f6c5da86a9bbe2660d3eab1ece`
  (baseline backup SHA-256
  `e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf`).
- Confidence: **observed** for files, hashes, timestamps and screenshot
  content; **derived** for the conclusion that startup reached the main
  workspace; **inferred/unknown** for anything not captured (UIA tree, process
  timeline, cleanup confirmation, later behaviour).
- Method: host launch of the patched `SCENE.exe` via
  `tools/verify_scene_launch.ps1 -WaitSeconds 30` on 2026-12-23 at
  08:57 UTC (GMT Standard Time, UTC+0). The launch was not in an isolated
  VM/sandbox and was performed by a concurrent worker in the same goal
  session, not by `tools/patch_scene_2027_license.py`.

## Host-execution disclosure

This run executed the patched vendor binary on the analysis host. That
contravenes `AGENTS.md` ground rule 2's isolation condition ("Static analysis
only unless the user explicitly asks for dynamic work in an isolated
environment"). It is recorded here explicitly rather than omitted. Side
effects observed on the host: a startup log in
`%LOCALAPPDATA%\Temp\SCENELogs\`, `projectStats.fsd` and an empty
`AutoSaves\` directory under `%LOCALAPPDATA%\FARO\SCENE\Data\`. No network
probe was made by the analysis tools. The patcher's own commands (`check`,
`apply`, `verify`, `restore`, copy tests) never launch `SCENE.exe`.

## Captured artifacts

| Artifact (in this directory unless noted) | Size | SHA-256 | Observed content / timestamp |
|---|---|---|---|
| `screenshot-main-window.png` | 106,257 B | `3724764e31889b682b814f184432868015381a3228d1ae214731f860cdc30b27` | Window title `Workspace - SCENE 2027.0.1`; main ribbon tabs `Manage project`, `Import and process`, `Register and align`, `Optimize and build`, `Explore and export`; no licence dialog visible in the captured window. Foreground terminal shows the `ql-scenelasp` session with `verify_scene_launch.ps1 -WaitSeconds 30` command and the goal status. Written 2026-12-23 08:57:53 UTC. |
| `screenshot-desktop.png` | 275,936 B | `16d5c88dd63a1b1cabf2449ce5bb80572badc06d4eeb5e7c037bbd8afba758a3` | Full primary-screen capture taken at the same time. Written 2026-12-23 08:57:52 UTC. |
| `scene-startup-log-261223-085720-16484.txt` | 42 B | `f384f6e90e10a5697a4359c3a0e677009e1e88a03c02e6cf05da877815bab967` | Copy of `%LOCALAPPDATA%\Temp\SCENELogs\SCENE_261223_085720_16484.log`, written 08:57:20 UTC. Exact contents: `iQscene Statistics` / `"iQLib" 15.0.1.17980`. |
| `projectStats-261223.txt` | 227 B | `3e8632200eccdd5d1e4c8408b4f759e973617ff2d2fe16e0853ce67e59905012` | Copy of `%LOCALAPPDATA%\FARO\SCENE\Data\projectStats.fsd` created 08:57 UTC; XML `<Root version="15.0.1.17980" format="0">`. Empty `%LOCALAPPDATA%\FARO\SCENE\Data\AutoSaves\` directory created 08:57 UTC. |

## Missing structured report and limitations

- `tools/verify_scene_launch.ps1` unconditionally writes
  `launch-report.json` (process list, UIA top-level window inventory, log
  tails, cleanup result), but **that file is absent**. The PowerShell harness
  (PID 3200, started 08:57:17 UTC) was observed hung after writing the two
  screenshots and was gone by 09:00:49 UTC; its `/tmp/scene-launch-run1.out`
  capture is 0 bytes. No UIA window inventory, process timeline or cleanup
  record was captured.
- At 09:00:49 UTC no `SCENE` or `libcef` processes were running on the host,
  and `Get-Process` found none. Cleanup by the harness itself is unconfirmed
  because no report was written.
- The screenshot shows the main workspace open within roughly 30 seconds of
  launch with no visible licence dialog; this is **partial** dynamic evidence
  that the startup gate was bypassed. It does not capture whether a dialog
  appears later, feature-level licence checks, service/network activity, or
  the skipped callback-wrapper side effects.
- Do not repeat host execution; any further dynamic verification should run
  on an isolated/disposable host with network disabled and a working harness.
