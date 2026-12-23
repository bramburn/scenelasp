# SCENE.exe 2027 deep-dive — licence handlers, dialogs, switches, CEF/URLs

- Targets:
  - `C:\Program Files\FARO\SCENE\2027.0.1.17980\SCENE.exe` — 6,115,200 B,
    SHA-256
    `e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf`
  - `C:\Program Files\FARO\SCENE\2027.0.1.17980\iQLib.dll` — 27,059,072 B,
    SHA-256
    `5b42c667d0690658028ef30dcf152862c76173d3229ff87a9a497c350a427526`
    (provides the imported `iQ::*` licence symbols referenced by SCENE.exe)
- Date: 2026-12-23
- Method: static Zword 0.2.3 analysis of `SCENE.exe` (binary_id = SHA-256;
  store `C:/Users/nitr0/zword/store`): `decompile` of
  `0x1400bf260`, `0x140019ef0`, `0x140031ab0`, `0x1400b1eb0`; `find-string`
  and `strings` queries; raw byte/string scan of SCENE.exe for CEF/flag
  literals. No execution, no DLL loading, no network access.
- Evidence location:
  - `evidence/raw/zword-scene-2027-decompile-0x1400bf260.txt` (startup licence
    gate)
  - `evidence/raw/zword-scene-2027-decompile-0x140019ef0.txt`
    (`CAppApp::slot_22`, update URL context)
  - `evidence/raw/zword-scene-2027-decompile-0x140031ab0.txt` (classic
    licence check + `DlgLicenseManager` creation + `-forceSceneSeatLicense`
    ignored message)
  - `evidence/raw/zword-scene-2027-decompile-0x1400b1eb0.txt` (HTML overlay
    licence dialog JS update)
  - `evidence/raw/zword-scene-2027-find-strings.json`,
    `…-strings-licens.json`, `…-inspect.json`, `…-sweep.json`,
    `…-find-strings.json`; `evidence/raw/network-strings-2027.json`;
    `docs-rea/scene-exe-analysis-2027.md`, `docs-rea/licence-chain-2027.md`,
    `docs-rea/update-channel.md`.
- Confidence: **observed** (addresses, strings, call names, literals from
  decompiled functions); **derived** (control-flow interpretation, threshold
  conversion, dialog roles); **inferred** (decompiler argument recovery is
  noted as inferred by Zword; names such as `slot_22` are inferred).

## 1. Summary

- SCENE.exe's startup licensing decision is implemented in
  **`sub_1400bf260`** (referenced by the log tag `iQ::startupLicenseGate`
  `0x140286b48`; source attribution `SplashScreenDialog.cpp`). It chooses
  between a **classic licence** (via `iQ::LicensingToolManager::loginMainProductOnce`
  → `iQ::iQLicenseManager`) and a **Sphere XG seat licence**
  (`iQ::LicensingToolManager::checkSceneSeatLicense` /
  `startSceneSeatLicenseMonitor`), remembers the last licence type
  (`rememberLicenseType(…, 1|2)`), and otherwise opens the start-up licence
  dialog via `iQ::StartupLicenseGate::activate` /
  `iQ::applySeatCheckToDialog` and waits in a message loop.
- **`-forceSceneSeatLicense`** is an observed test command-line switch that
  skips the classic licence check and asks Sphere XG for a seat; a second
  literal says it is ignored when the product “cannot be licensed through a
  Sphere XG seat”.
- The licence dialog is an **HTML/WebView overlay**: `sub_1400b1eb0` builds
  `window.sceneLicenseDialog.update(<text>);` and calls
  `iQ::HtmlOverlay::executeJavaScript` (100 ms timer).
- The **classic licence check block** in `sub_140031ab0` calls
  `iQ::iQLicenseManager::the`, `checkLicense(version, …, &result)`, `report(...)`
  and constructs `iQ::DlgLicenseManager` when check fails. UI strings
  “Checking your Sphere XG subscription…” and “Waiting for the license
  activation in the FARO Licensing Manager…” show the 2027 activation UI is
  routed through the FARO Licensing Manager / Sphere XG flow rather than the
  2019 HASP dialogs.
- The application update URL
  `https://farosoftwareupdate.websharecloud.com/scene/newVersions.json`
  appears in the decompiled `CAppApp::slot_22` (`0x140019ef0`).
- CEF configuration strings hard-code GPU/ANGLE/proxy flags (e.g.
  `--use-angle=d3d11 --disable-vulkan --disable-gpu-vsync`, `--no-proxy-server`,
  `--do-not-de-elevate`) and `cef_logfile.txt`; `SCENE.exe` imports 30
  functions from `libcef.dll` (observed in the PE import table).

## 2. Startup licence gate — `sub_1400bf260`

Decompiled in `evidence/raw/zword-scene-2027-decompile-0x1400bf260.txt`
(662 lines; Zword does not resolve a name; `find-string` associates the
`iQ::startupLicenseGate` log tag and gate messages with this function).
Source path emitted by its log calls:
`C:\Dev\BuildAgent\work\87ba3ea94c3eb191\ScanSoftware\FAROScene\App\SplashScreenDialog.cpp`
(`0x140286a70`). Observed log line IDs include 0x11f (`-forceSceneSeatLicense`
skip), 0x123 (seat-first), 0x13a, 0x144, 0x14e, 0x166, 0x16a, 0x16e, 0x1af,
0x1b7.

### 2.1 Decision flow (derived from pseudocode)

1. **Last-used preference**: reads
   `iQ::LicensingToolManager::lastUsedLicenseType(r9)`. If the last type is 2
   (Sphere XG seat), the seat check is attempted first and logs
   `The Sphere XG seat license was used last time, checking it first.`
   (`0x140286c40`).
2. **Force switch**: if `-forceSceneSeatLicense` is active, logs
   `-forceSceneSeatLicense: skipping the classic license and asking Sphere XG for a seat. This is a test setting.`
   (`0x140286b60`) and skips the classic check.
3. **Classic licence path**: calls
   `iQ::LicensingToolManager::loginMainProductOnce(r9, …)`; on success logs
   `A classic license was activated, continuing start-up.` (`0x140287170`) and
   calls `iQ::LicensingToolManager::rememberLicenseType(…, 1)`.
4. **Seat path**: calls
   `iQ::LicensingToolManager::checkSceneSeatLicense(r9, &local_288)`; if a
   seat result is present it also consults `loginMainProductOnce`; then:
   - if a classic licence is found, logs
     `A classic license was found, the Sphere XG seat license is not used.`
     (`0x140286cd0`), discards the seat verdict
     (`iQ::LicensingToolManager::discardSceneSeatVerdict`), remembers type 1 and
     returns to start-up without a dialog;
   - if a valid Sphere XG seat licence is found, starts
     `iQ::LicensingToolManager::startSceneSeatLicenseMonitor(r9)`, logs
     `A Sphere XG seat license was found, continuing start-up.`
     (`0x140286ad0`), remembers type 2 and returns success.
5. **Cached seat expiry thresholds**: the code compares a remaining-seconds
   value (`local_280.field_48` / `local_280.field_30`) against:
   - `0x2a300` = **172,800 s = 48 h** — “The Sphere XG licensing session runs
     out in less than … seconds, asking the user to sign in again.”
     (`0x140286dc0` / `0x140286d60`); sets a reminder branch.
   - `0x93a80` = **604,800 s = 7 days** — “Running on a cached Sphere XG seat
     license with more than the reminder period left, starting without a
     reminder. Time remaining: …” (`0x140286e30`).
   - between those values: “Running on a cached Sphere XG seat license,
     reminding the user to sign in.” (`0x140286f40`).
6. **No licence**: logs
   `No license found, asking the user through the splash screen dialog.`
   (`0x140286fe0`), calls `iQ::StartupLicenseGate::activate()`, builds the
   dialog context via `iQ::applySeatCheckToDialog(...)`, attaches the gate
   callback, and waits (`iQ::StartupLicenseGate::wait()` or `wait(0x7d0)`;
   `0x7d0` = **2,000 ms**). The switch over `wait()` results handles closing
   (`SCENE is closing while the start-up license dialog is open.`,
   `0x140287070`), “nothing while it was open”
   (`0x1402870f0`), and re-attempts classic login
   (`loginMainProductOnce`) on dialog completion; success logs
   `A classic license was activated, continuing start-up.` (`0x140287170`) and
   calls `rememberLicenseType(…, 1)`.
7. On all paths the function calls `iQ::StartupLicenseGate::deactivate()`
   before returning 1 (continue) or 0 (abort/close).

The decompiled text also shows the result struct at
`local_res20.field_0` and repeated ref-counted pointer releases (Zword
`field_8`/`field_c` patterns) — an artifact of shared-pointer cleanup, not
licence state.

### 2.2 Observed licence-gate strings

| String | Address | Role (inferred) |
|---|---|---|
| `iQ::startupLicenseGate` | `0x140286b48` | log tag for gate messages |
| `The Sphere XG seat license was used last time, checking it first.` | `0x140286c40` | seat-first log |
| `-forceSceneSeatLicense: skipping the classic license and asking Sphere XG for a seat. This is a test setting.` | `0x140286b60` | test switch log |
| `-forceSceneSeatLicense is ignored: ` / ` cannot be licensed through a Sphere XG seat.` | `0x140277220` / `0x1402771c0` | ignored switch message (`sub_140031ab0`, lines 427–428) |
| `A classic license was found, the Sphere XG seat license is not used.` | `0x140286cd0` | classic wins |
| `A Sphere XG seat license was found, continuing start-up.` | `0x140286ad0` | seat wins |
| `A classic license was activated, continuing start-up.` | `0x140287170` | dialog completed classic login |
| `No license found, asking the user through the splash screen dialog.` | `0x140286fe0` | open dialog |
| `The Sphere XG licensing session runs out in less than ` / ` seconds, asking the user to sign in again.` | `0x140286dc0` / `0x140286d60` | 48 h reminder |
| `Running on a cached Sphere XG seat license with more than the reminder period left, starting without a reminder. Time remaining: ` | `0x140286e30` | >= 7 days cached |
| `Running on a cached Sphere XG seat license, reminding the user to sign in.` | `0x140286f40` | 48 h–7 d cached |
| `SCENE is closing while the start-up license dialog is open.` | `0x140287070` | close during dialog |
| `The start-up license gate reported nothing while it was open.` | `0x1402870f0` | empty result |

## 3. Classic licence check and product activation handlers

### 3.1 `sub_140031ab0` — classic check + `DlgLicenseManager`

In `…-0x140031ab0.txt` (527 lines), the licence block constructs
`iQ::iQLicenseManager::the(&local_1a8)`, gets the version with
`iQ::Version::getAppVersion(g_14026f9e0)`, calls
`iQ::iQLicenseManager::checkLicense(v25, &local_168, v26, 0, &local_res8)`
(lines 227–234) and `iQ::iQLicenseManager::report(local_1a8.field_0, v30)`
when the result indicates a problem. When the check fails it allocates a
`0x868`-byte object and constructs
`iQ::DlgLicenseManager::DlgLicenseManager(v38, v37, &local_e0, v35)` with
`iQ::getSafeMainWnd` (lines 261–267) — i.e. the MFC `DlgLicenseManager` class
exported by `iQLib.dll` is the fallback UI. The same function also checks the
`-forceSceneSeatLicense` case and logs
`-forceSceneSeatLicense is ignored: ` + app name + ` cannot be licensed through a Sphere XG seat.`
(lines 427–428).

The surrounding function also performs unrelated start-up work (plugin
defaults/`getDefaultPluginsToLoad`, `postInitPlugins`, shortcut creation,
`\\tst.fws` probe); only the licence check block is attributed to licensing
here.

### 3.2 Resource-driven command map (`ID_LICENSE_MANAGER`, `ID_PRODUCT_ACTIVATION`)

`find-string` and the raw `.rsrc` strings show the command XML mapping (no
resolved code reference; the command framework looks these up by resource
string):

- `ID_LICENSE_MANAGER" object="LicenseManager:Create"/>` at `0x1403f59e8`
  (`ID_LICENSE_MANAGER` define at `0x140408a13`)
- `ID_PRODUCT_ACTIVATION" object="ProductActivation:Create"/>` at
  `0x1403f5de1` (`ID_PRODUCT_ACTIVATION` define at `0x14040e50a`)

### 3.3 Activation / Sphere XG UI strings (2027 string tables)

`find-string` finds these in SCENE.exe string tables (zero resolved code
references; UI resource text):

- `Enter product key` at `0x1405dc60c`, followed by
  `Product keys usually come with perpetual licenses or legacy subscriptions.`
- `Checking your Sphere XG subscription...` and
  `Waiting for the license activation in the FARO Licensing Manager...` at
  `0x1405dc880`
- `Exit %s` at `0x1405dc880` (adjacent run)
- `Please note: For using the new version a new license could be required.`
  (`0x1405c4434` / `0x1405d996c` in the string-scan output)
- `License Manager to view and alter installed licenses` (2027 string-table
  fragment around `0x1405cf6c2` from the `licens` string capture)

The older 2019-style `IDS_HASP_LM` string query returned **0** hits in the
2027 Zword inventory; the 2027 text instead names the **FARO Licensing
Manager** and **Sphere XG** (observed).

### 3.4 HTML overlay licence dialog — `sub_1400b1eb0`

Decompiled in `…-0x1400b1eb0.txt` (61 lines). When a non-empty dialog string
is available and an overlay exists, it builds:

- `window.sceneLicenseDialog.update(` (`0x140285be0`) + the string +
  `);` (`0x140285c24`), then calls
  `iQ::HtmlOverlay::executeJavaScript(rcx[0x2f], rsp - 0x38)`;
- uses `SetTimer(..., 1, 0x64, ...)` / `KillTimer(..., 1)` (`0x64` = 100 ms)
  when no string/overlay is ready or JS execution fails, so the dialog text is
  pushed to the HTML overlay asynchronously. `find-string` also references
  `window.sceneLicenseDialog.update(` from `0x1400b1d80` and `0x1400b1de0`
  (sibling handlers in the same overlay/dialog class).

**Derived:** the SCENE 2027 licence/activation dialog is an HTML overlay
(Chromium/CEF) exposing a JS object `window.sceneLicenseDialog`, not a pure
Win32 dialog; classic `DlgLicenseManager` remains as the MFC fallback UI.

## 4. Command-line switches

- **`-forceSceneSeatLicense`** — observed test switch; single-dash spelling
  in logs (`0x140286b60` / `0x140277220`). Behaviour: bypass classic licence,
  ask Sphere XG for a seat; ignored (with reason) for products that cannot be
  licensed through a Sphere XG seat.
- A raw printable-string scan of `SCENE.exe` (ASCII and UTF-16LE runs) for
  strings matching `^--?[A-Za-z][A-Za-z0-9_-]{2,40}$` found only CDB-style
  debugger switches (`-czbb`, `-DHWZXLOLLC9P`, …), CEF flags below, and
  `-Infinity` — no other SCENE business switches of that shape were found
  (partial coverage; switches may be composed at runtime).
- `-forceSceneSeatLicense` is the only SCENE licence-related switch observed
  in this pass.

## 5. CEF / Chromium flags and imports

`SCENE.exe` imports **30** functions from `libcef.dll` (PE import table,
`docs-rea/scene-exe-analysis-2027.md`), including `cef_initialize`,
`cef_browser_host_create_browser`, `cef_api_hash`, `cef_shutdown`,
`cef_string_*` helpers. The strings below are literal CEF command-line flags
found in `SCENE.exe` (file offsets are byte offsets; VA = `0x140000000 +
offset + 0xC00` for the `.rdata` region containing them; observed strings, no
code-reference assertion):

| Literal | File offset | VA |
|---|---|---|
| `--disable-gpu-shader-disk-cache` | 2,671,280 | `0x14028ceb0` |
| `--disable-gpu-process-prelaunch` | 2,671,344 | `0x14028cef0` |
| `--no-proxy-server` | 2,671,408 | `0x14028cf30` |
| `127.0.0.1` | 2,671,448 | `0x14028cf58` |
| `--proxy-bypass-list` | 2,671,472 | `0x14028cf70` |
| `--disable-vulkan` | 2,671,512 | `0x14028cf98` |
| `--use-angle` | 2,671,544 | `0x14028cfb8` |
| `--disable-gpu-vsync` | 2,671,560 | `0x14028cfc8` |
| `--disable-gpu` | 2,671,584 | `0x14028cfe0` |
| `--disable-gpu-compositing` | 2,671,616 | `0x14028d000` |
| `--do-not-de-elevate` | 2,671,672 | `0x14028d038` |
| `remote-allow-origins` | 2,672,184 | `0x14028d138` |
| `cef_logfile.txt` | 2,672,016 | `0x14028d190` |
| `libcef_process.exe` | 2,672,064 | `0x14028d1c0` |
| `--use-angle=d3d11 --disable-vulkan --disable-gpu-vsync` | 2,672,112 | `0x14028d1f0` |

**Xref-confirmed usage:** two further Zword decompilations show these literals
being installed as CEF switches via `cef_string_utf16_set`:

- `sub_1400eff60` (Zword inferred `vtable_14028ce08::vfunc_0`; 32.7 KB
  pseudocode) sets `--disable-gpu-shader-disk-cache` (len 0x1f),
  `--disable-gpu-process-prelaunch` (0x1f), `--no-proxy-server` (0x11),
  `127.0.0.1` (0x9, placed on the proxy-bypass string slot),
  `--proxy-bypass-list` (0x13), `--disable-gpu` (0xd),
  `--disable-gpu-compositing` (0x19), `--do-not-de-elevate` (0x13), plus a
  dynamically built switch string and `remote-allow-origins` (0x14).
- `sub_1400f1280` appends `libcef_process.exe`, sets `cef_logfile.txt`,
  `--use-angle=d3d11 --disable-vulkan --disable-gpu-vsync` (0x36),
  creates/uses a `CEFCache` directory, logs
  `Could not create CEF instance directory` / `Could not create CEF cache directory`,
  and reports `CefInitialize failed with exit code …`.

**Derived / inferred:** SCENE configures CEF for ANGLE D3D11 rendering with
Vulkan disabled, GPU vsync/compositing/shader-cache tweaks, no system proxy
with a loopback bypass (`--no-proxy-server` + `--proxy-bypass-list` /
`127.0.0.1`), no-de-elevation (`--do-not-de-elevate`), and a
`remote-allow-origins` switch; the combined `--use-angle=d3d11 …` literal is
passed as one switch string. Evidence:
`evidence/raw/zword-scene-2027-decompile-1400eff60.json`,
`…-decompile-1400f1280.json`. The process was not run, so runtime argv values
beyond these string literals remain unobserved.

## 6. Update check context in `CAppApp::slot_22`

`0x140019ef0` decompiles as `CAppApp::slot_22` (Zword inferred
`vtable_140273dd8::vfunc_22`). At line 837 it builds
`https://farosoftwareupdate.websharecloud.com/scene/newVersions.json`
(`0x140277110`) and passes it into `sub_140013820(..., appName, url)` followed
by `sub_14000ca60` / `sub_14002b310`, inside a block guarded by app settings /
`iQ::DlgBaseBlock::isBlocked` and registry/UI choices (`0xb8`, `0xb9`
commands). Strings nearby in `SCENE.exe`/`iQLib.dll` include
`iQ::UpdateChecker::httpRequest`, `getVersionNumberFromJson`, `CheckUpdates`,
`UpdateUrl`, and `IDS_UPDATER_DL_NEW_VERSION` (46200).

Two exported `iQ::UpdateChecker` functions were also decompiled directly
(named by the PE export table in Zword):

- **`iQ::UpdateChecker::httpRequest`** at `0x1401ccfd0`
  (`?httpRequest@UpdateChecker@iQ@@YA_NVString@LS_1_1@@AEBV34@AEAV34@@Z`):
  appends `\?application=` (`0x1402addb8`) and `&version=`
  (`0x1402adda0`) to the request, logs
  `UpdateChecker: Http request to server of json file failed.`
  (`0x1402ade60`) with source attribution
  `C:\Dev\BuildAgent\work\87ba3ea94c3eb191\ScanSoftware\FAROScene\App\UpdateChecker.cpp`
  (`0x1402ade00`, line 0x32).
- **`iQ::UpdateChecker::getVersionNumberFromJson`** at `0x1401cc920`
  (`?getVersionNumberFromJson@UpdateChecker@iQ@@…`): parses the manifest and
  emits error logs `UpdateChecker: Could not load json string.`
  (`0x1402adf10`), `… Could not find valid product URL in parsed json file.`
  (`0x1402adf80`), `… Could not find valid version in parsed json file.`
  (`0x1402ae020`), `… Could not find valid prettyversion in parsed json file.`
  (`0x1402ae0c0`), and `… Could not find product in parsed json file.`
  (`0x1402ae150`).

Evidence: `evidence/raw/zword-scene-2027-decompile-1401ccfd0.json` and
`…-decompile-1401cc920.json`. See [`update-channel.md`](update-channel.md) for
the endpoint tables and telemetry findings.

## 7. Evidence table

| Finding | Evidence |
|---|---|
| Startup licence gate pseudocode, thresholds, messages, helper calls | `evidence/raw/zword-scene-2027-decompile-0x1400bf260.txt`; Zword `find-string` refs in `evidence/raw/zword-scene-2027-find-strings.json` |
| Classic check, `DlgLicenseManager`, `-forceSceneSeatLicense is ignored` | `evidence/raw/zword-scene-2027-decompile-0x140031ab0.txt` lines 227–267, 427–428 |
| HTML overlay JS update | `evidence/raw/zword-scene-2027-decompile-0x1400b1eb0.txt`; `find-string` refs 0x1400b1eb0/0x1400b1d80/0x1400b1de0 in `…-find-strings.json` |
| Update URL in `CAppApp::slot_22` | `evidence/raw/zword-scene-2027-decompile-0x140019ef0.txt` line 837; `network-strings-2027.json` hit at file offset 2,581,776 |
| Resource command XML + UI strings + offsets | `evidence/raw/zword-scene-2027-strings-licens.json`, `…-find-strings.json`; raw scan of `SCENE.exe` |
| CEF flags + libcef imports | `evidence/raw/zword-scene-2027-decompile-1400eff60.json`, `…-decompile-1400f1280.json`; raw string scan (file offsets in §5); `docs-rea/scene-exe-analysis-2027.md` import table |
| UpdateChecker exports | `evidence/raw/zword-scene-2027-decompile-1401cc920.json`, `…-decompile-1401ccfd0.json` |
| PE/hardening/import/export context | REA evidence IDs listed in `docs-rea/scene-exe-analysis-2027.md` |
| Network endpoints summary | `evidence/raw/network-strings-2027.json`, [`update-channel.md`](update-channel.md) |
| Licensing child process chain | `docs-rea/licence-chain-2027.md` |

## Unknowns / next probes

- **Seat-licence backend**: how `iQ::LicensingToolManager::checkSceneSeatLicense`
  talks to Sphere XG (which library/process/endpoint) is not resolved here;
  the implementation is exported by `iQLib.dll`, not `SCENE.exe`. Next probe:
  locate and decompile the `iQLib.dll` `LicensingToolManager` exports with
  Zword/REA (static) and search for `faro-cloud`/Sphere/XG URLs there.
- **Classic feature IDs/arguments**: `loginMainProductOnce` and
  `checkLicense` take app/version strings; their internal feature/vendor-code
  logic lives in `iQLib.dll` / `Faro.Licensing.Standalone.dll` /
  `LicensingTool\*`, not decompiled here.
- **`-forceSceneSeatLicense` parser**: the switch is observed only through log
  strings; exact command-line parsing/registration (and any hidden aliases) is
  not traced. Probe `CAppApp` command-line setup functions around
  `sub_140031ab0`/`sub_140019ef0`.
- **CEF flag runtime values**: `sub_1400eff60` / `sub_1400f1280` show the flag
  strings being set via `cef_string_utf16_set`, but some switch values are
  built dynamically (`v107`/variable arguments) and the actual argv was not
  observed (no execution); tracing those dynamic strings is a next probe.
- **HTML overlay licence dialog content**: the `window.sceneLicenseDialog`
  HTML/JS implementation is likely inside `HtmlResources\resources*.dat` or
  remote content; static parsing of those packs is a next probe.
- **`sendUsageData.json` caller**: Zword's partial reference index resolved no
  code ref for `0x1402ae1d0`; use Ghidra/REA xrefs or `ServiceLib` callers.
- **Sentry DSN / crash upload endpoint**: `SentryUrl` / `REMOTE_CONFIG_URL`
  symbols exist in `iQLib.dll`; the actual endpoint was not recovered; inspect
  `crashHandlerV2.json` handling and `CrashHandler.exe` configuration.
- **Zword arg/name recovery**: decompiler output marks many arguments and
  names as inferred (`/* arguments inferred */`, `slot_22`); treat dereference
  shapes and indirect call targets as derived, not source-level certainties.
