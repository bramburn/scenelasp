# Update channel, telemetry and embedded endpoints — FARO SCENE 2027.0.1.17980

- Targets:
  - `SCENE.exe` 6,115,200 B, SHA-256
    `e8ce4543301cac2e6c4047254cf9816d107f8ddc24a4adab84cea17ee2d743cf`
  - `iQLib.dll` 27,059,072 B, SHA-256
    `5b42c667d0690658028ef30dcf152862c76173d3229ff87a9a497c350a427526`
  - companion files under `C:\Program Files\FARO\SCENE\2027.0.1.17980\`
    (`ServiceLib.dll`, `crashhandler\CrashHandler.exe`, `FARO.SCENE.LicensingTool.exe`
    in `LicensingTool\`, `FaroRUS.exe`, `Apps\SCENE_2go\…` web assets),
    `C:\ProgramData\FARO Technologies\InTouch\Applications\Licensing
    Service\2.1.201\` (`Faro.Licensing.Server.dll`, configs),
    `C:\Program Files (x86)\Common Files\Aladdin Shared\HASP\hasplm.ini`,
    `C:\Program Files\Mosquitto\mosquitto.conf`, and selected files described
    in `evidence/raw/network-strings-2027.json` (`scan`/`hits`).
- Date: 2026-12-23
- Method: static, read-only byte/string extraction (Python stdlib) over 223
  selected files (155,772,783 B scanned; 4,733 files explicitly excluded as
  out-of-scope assets/binaries, see limitations) plus Zword 0.2.3 decompilation
  and string lookup of `SCENE.exe` (`evidence/raw/zword-scene-2027-*`). No
  process was executed, no DLL loaded, no DNS/HTTP request made.
- Evidence location:
  `evidence/raw/network-strings-2027.json` (schema
  `scenelasp.network-strings-2027.v1`, generated 2026-12-23T00:14:41Z: 1,037
  deduplicated hits, 255 unique URLs, 157 unique hosts, 300 "interesting"
  strings); `evidence/raw/zword-scene-2027-find-strings.json`,
  `…-strings-licens.json`, `…-decompile-0x140019ef0.txt`,
  `…-decompile-0x1400bf260.txt`; `docs-rea/scene-exe-deepdive-2027.md`,
  `docs-rea/licence-chain-2027.md`.
- Confidence: **observed** (literal strings/config values and file offsets);
  **derived** (grouping, source attribution, scheme/host split); **inferred**
  (purpose of an endpoint from its name/caller context; no network behaviour
  was tested).

## 1. Summary

- **SCENE application update check** points at
  `https://farosoftwareupdate.websharecloud.com/scene/newVersions.json`
  (UTF-16LE at `SCENE.exe` VA `0x140277110`, file offset 2,581,776; the
  decompiled `CAppApp::slot_22` at `0x140019ef0` builds this URL and passes it
  into the update-check path).
- **Usage/telemetry upload** targets
  `https://farosoftwareupdate.websharecloud.com/scene/sendUsageData.json`
  (UTF-16LE at VA `0x1402ae1d0`, file offset 2,807,248; no resolved code
  reference from the partial Zword index). Supporting strings exist in
  `ServiceLib.dll` (`SendUsageData`, `NeedQuerySendUsageData`,
  `JSON_ATTR_GENERAL_SEND_USAGE_DATA`,
  `JSON_ATTR_GENERAL_QUERY_SEND_USAGE_DATA`, file offsets 601,080 / 601,144 /
  753,860 / 753,940) and `iQLib.dll` (`UsageData` offset 17,886,416, Loggly
  sink symbols).
- **Crash reporting** uses the same first-party host:
  `https://farosoftwareupdate.websharecloud.com/scene/crashHandlerV2.json`
  (`iQLib.dll` file offset 17,755,840), next to `SentryUrl` (offset 17,756,000)
  and `CrashHandler::REMOTE_CONFIG_URL` symbols; `crashhandler\CrashHandler.exe`
  contains `sentry[tags][`, `sentry[user][username]`,
  `sentry[user][summary]`, `sentry[release][version]` strings (offsets
  1,005,776–1,005,856) and Crashpad URLs (`crashpad.chromium.org`). No complete
  Sentry DSN/endpoint was recovered.
- **Licensing/cloud endpoints** in the InTouch Licensing Service and tool:
  `https://urlmanager.faro-cloud.com/api/v1` (config + `Faro.Licensing.Core.dll`),
  `https://licensing-activation.faro-cloud.com/` and
  `https://licensing-update.faro-cloud.com/` (plus `dev.` and `staging.`
  variants), `http://license.faro.com:6780/flm/` (in
  `FARO.SCENE.LicensingTool.exe`), and `https://faro.sentinelcloud.com`
  (EMS URL in `hasplm.ini`).
- **WebShare/Sphere integration** endpoints live mainly in the bundled SCENE
  2go web assets (`Apps\SCENE_2go\…`): `faro.websharecloud.com`,
  `faro.webshare-america.com`, `s.websharecloud.com`, Mapbox tiles with an
  embedded `pk.` access token, a Jira issue-collector URL, and an Azure Key
  Vault URL in `HoloBuilderPlugin.dll`.
- **Logging**: `iQLib.dll` contains a Loggly sink (`LogglySink`,
  `toggleLogglySink`, `setupLogglySink`, `directUploadLogEntry`,
  `uploadTemporaryFiles`), the Licensing Tool exposes `LogglyConsent` /
  `get_LogglyConsent` / `set_LogglyConsent`, and the Licensing
  Service/Manager ship `Serilog.Sinks.Loggly` + `loggly-csharp`; the shipped
  `Loggly.Config.dll` defaults to `logs-01.loggly.com` and
  `https://{0}.loggly.com/`.

## 2. Application update / usage / crash endpoints

| Purpose (inferred) | URL / literal | Source and location | Confidence |
|---|---|---|---|
| Version manifest | `https://farosoftwareupdate.websharecloud.com/scene/newVersions.json` | `SCENE.exe` VA `0x140277110`, file offset 2,581,776 (UTF-16LE); decompiled in `CAppApp::slot_22` (`0x140019ef0`) | observed URL; update-check role inferred from `newVersions` + caller |
| Usage data | `https://farosoftwareupdate.websharecloud.com/scene/sendUsageData.json` | `SCENE.exe` VA `0x1402ae1d0`, file offset 2,807,248 (UTF-16LE) | observed URL; telemetry role inferred from name + `UsageData` strings |
| Crash configuration | `https://farosoftwareupdate.websharecloud.com/scene/crashHandlerV2.json` | `iQLib.dll` file offset 17,755,840; `SentryUrl` at 17,756,000 | observed |
| News feed | `https://farosoftwareupdate.websharecloud.com/scene/sceneNews.json` | `iQLib.dll` file offset 18,550,592 | observed URL; feed role inferred |
| Usage staging folder | `SCENEUsageData\` | `SCENE.exe` file offset 2,578,552 | observed literal |
| Update checker functions | `iQ::UpdateChecker::httpRequest` at `0x1401ccfd0` (appends `?application=` / `&version=`, failure log `UpdateChecker: Http request to server of json file failed.`); `iQ::UpdateChecker::getVersionNumberFromJson` at `0x1401cc920` (parses product/version/prettyversion fields) | `evidence/raw/zword-scene-2027-decompile-1401ccfd0.json`, `…-decompile-1401cc920.json`; source path `UpdateChecker.cpp` (`0x1402ade00`) | observed decompiled functions |
| Update checker symbols | `CheckUpdates`, `UpdateUrl`, `IDS_UPDATER_DL_NEW_VERSION` (46200), `IDC_CHECK_UPDATE_SPATIAL_DB` (13157) | `SCENE.exe`/`iQLib.dll` symbols/strings (see `evidence/raw/network-strings-2027.json`, `evidence/raw/zword-scene-2027-*`) | observed symbols |
| Usage-data settings | `JSON_ATTR_GENERAL_SEND_USAGE_DATA`, `JSON_ATTR_GENERAL_QUERY_SEND_USAGE_DATA`, `SendUsageData`, `NeedQuerySendUsageData` | `ServiceLib.dll` file offsets 753,940 / 753,860 / 601,080 / 601,144 | observed |
| Crash tags | `sentry[tags][`, `sentry[user][username]`, `sentry[user][summary]`, `sentry[release][version]` | `crashhandler\CrashHandler.exe` file offsets 1,005,776–1,005,856 | observed |
| Crashpad references | `https://crashpad.chromium.org/`, `https://crashpad.chromium.org/bug/new` | `crashhandler\CrashHandler.exe` file offsets 1,068,640 / 1,068,680 | observed (library documentation URLs) |

## 3. Licensing / cloud endpoints

All values are literal strings/configuration values read from disk; none were
contacted.

| Host / URL | Source and location | Notes |
|---|---|---|
| `https://urlmanager.faro-cloud.com/api/v1` | `Faro.Licensing.Server` `appsettings.json` line 9 (`UrlManagerLink`); `Faro.Licensing.Core.dll` file offset 52,579 (also in Licensing Manager copy) | observed config; URL-manager API base |
| `https://licensing-activation.faro-cloud.com/` | `Faro.Licensing.Server.dll` file offset 103,420 (UTF-16LE) | observed; production activation host |
| `https://licensing-update.faro-cloud.com/` | `Faro.Licensing.Server.dll` file offset 103,510 | observed; production update host |
| `https://licensing-activation.dev.faro-cloud.com/` | `Faro.Licensing.Server.dll` file offset 103,028 | observed; dev host |
| `https://licensing-update.dev.faro-cloud.com/` | `Faro.Licensing.Server.dll` file offset 103,126 | observed; dev host |
| `https://licensing-activation.staging.faro-cloud.com/` | `Faro.Licensing.Server.dll` file offset 103,216 | observed; staging host |
| `https://licensing-update.staging.faro-cloud.com/` | `Faro.Licensing.Server.dll` file offset 103,322 | observed; staging host |
| `http://license.faro.com:6780/flm/` | `LicensingTool\FARO.SCENE.LicensingTool.exe` file offset 26,467 (UTF-16LE) | observed; plain HTTP to `license.faro.com:6780` path `/flm/` |
| `https://faro.sentinelcloud.com` | `Aladdin Shared\HASP\hasplm.ini` line 79 (`emsurl`, line starts with UTF-8 BOM) | observed; Sentinel EMS URL |
| `http://localhost:8080`, `http://127.0.0.1:8080` | `hasplm.ini` lines 58–60; also `LicensingTool\FaroRUS.exe` | observed; local EMS endpoints |
| `sentinelcustomer.gemalto.com` | `FaroRUS.exe` file offset 9,136,216 | observed host token |
| `get_LogglyConsent` / `set_LogglyConsent` / `LogglyConsent`; `Error while running the auto-update:` | `FARO.SCENE.LicensingTool.exe` file offsets 22,928 / 22,946 / 24,356 / 26,583 | observed; licensing tool has its own auto-update error and Loggly consent controls |
| `AutoUpdateService`, `UpdateLicenses`, `OnCheckTimerElapsed`, `SubscribeToHeartBeatManager`, `LastAutoUpdateDate`, `AutoUpdatePeriodicity` | `Faro.Licensing.Server.dll` file offsets 75,984 / 104,834 / 122,004–122,232; `Faro.Licensing.Core.dll` offsets 36,309–46,738 | observed; service-side license auto-update loop |

## 4. WebShare / Sphere / companion app endpoints

| URL / host | Source | Notes |
|---|---|---|
| `https://faro.websharecloud.com`, `https://faro.websharecloud.com/domain/ui/list/`, `/domain/ui/onpremise/` | `Apps\SCENE_2go\A_1.4.0.0\source\3.0.1.101\partials\domainlistbox.html` (lines 21, 45), `domainstartbox.html` (lines 18, 32), `domainstartbox.html` line 38 | WebShare/Sphere on-premise domain UI |
| `https://faro.webshare-america.com`, `https://faro.webshare-america.com/domain/ui/list/`, `/onpremise/` | same partials (US region) | observed |
| `https://s.websharecloud.com/links/ws/`, `https://s.websharecloud.com/ws/assets/`, `https://s.websharecloud.com/links/ws/order-eu.html`, `https://s.websharecloud.com/links/ws/manual-browser.html` | `config-s2go.js` lines 9/14, `scene-2go.min.js` line 1, `unsupportedbrowser.html` line 21 | observed |
| `https://www.farosphere.com`, `https://www.dev.farosphere.com`, `https://www.stg.farosphere.com`, `https://farosphere.com` legal/cookie/terms/privacy/data-processing pages | `scene-2go.min.js` line 1; `legalpage.html` lines 15–56 | observed |
| `https://api.mapbox.com/styles/v1/websharecloud/ck88uz62i03ko1inqqfmyqqlz/tiles/…?access_token=pk.eyJ1Ijoid2Vic2hhcmVjbG91ZCIsImEiOiJtcmJiaVc4In0.3ry7H-r8z8GCUFb7c5u7hg…` | `scene-2go.min.js` line 1 | observed Mapbox style/tile URL with an embedded public `pk.` token; no network test |
| `https://faro01.atlassian.net/s/d41d8cd98f00b204e9800998ecf8427e-T/…/jira-issue-collector-plugin:issuecollector-…` | `scene-2go.min.js` line 1 | observed Jira issue-collector script URL |
| `https://knowledge.faro.com/Software/FARO_Sphere/Sphere/Setting_up_a_Sphere_Account_For_Webshare_Cloud_Users`, `…/FARO_SCENE/SCENE/Log_in_to_WebShare_with_a_Sphere_User_Account_in_SCENE` | `Apps\SCENE_2go\…\login.html` lines 30–31 | observed help links |
| `https://github.com/dot-asm` | `HB.HttpClient.dll`, `HoloBuilderPlugin.dll`, etc. (4 hits) | observed; third-party library reference |
| `https://hb-core-api-com-dev.vault.azure.net/keys/user-licenses/ec3558eb7688426ea4e73db24371adfa` | `HoloBuilderPlugin.dll` file offset 5,772,544 | observed Azure Key Vault **dev** endpoint (identifier only, no key material in the string) |

## 5. SCENE help / support / marketing links

| URL / literal | Source and location |
|---|---|
| `https://faroscene.websharecloud.com/links/3dappcenter.html`, `…/tutorial.html`, `…/support.html`, `…/quote.html` | `iQLib.dll` file offsets 18,466,144 / 18,466,272 / 18,466,384 / 18,466,496 |
| `https://farosoftwareupdate.websharecloud.com/links/SceneWebshareUploadLoginManual.html` | `iQLib.dll` file offset 26,817,194 |
| `https://help.holobuilder.com/en/collections/9864205-sphere-xg`, `https://help.holobuilder.com/en/articles/9914790-create-sphere-xg-account-and-sign-in` | `SCENE.exe` file offsets 2,644,984 / 2,645,088 |
| `https://www.faro.com/privacy-policy` | `crash_dialog.dll` file offset 1,053,717 |
| `https://www.faro.com/en/Products/Request-Support` | `Apps\SCENE_2go\…\headerbar.html` line 237 |
| `https://maps.google.de/?t=h&q=` | `iQLib.dll` file offset 17,808,952 (map link base) |
| `support@faroeurope.com` | `SCENE.exe` file offset 5,940,680 |
| `support@faro.com`, `SCENE-Licensing@faroeurope.com`, `SCENE-Bug-Report@faroeurope.com` | `iQLib.dll` file offsets 18,465,888 / 18,466,008 / 18,466,080 |
| `http://www.FARO.com` | `FARO.url` line 2 |

## 6. Unresolved endpoint-like fragments

- `https://core.api` (`iQLib.dll` file offset 17,831,776) and
  `https://v2.project.api` (`iQLib.dll` file offset 17,831,800) are printable
  fragments that end at binary data; the complete hostnames are not recovered
  (may be composed at runtime or stored in a resource pack).
- `http://localhost:8400` (`iQLib.dll` file offset 18,550,464) — local
  service/callback port; purpose not established.
- `https://core.api` / `v2.project.api` and any URLs in
  `HtmlResources\resources*.dat` were not parsed (`resources*.dat` excluded as
  binary resource packs).
- `FaroRUS.exe` carries an embedded Mozilla Public Suffix List (509 bare host
  tokens suppressed as non-endpoint noise); URLs from that binary were kept.

## 7. Logging and consent observations

- `iQLib.dll`: Loggly sink symbols and functions (file offsets approx.
  24,282,222 / 24,446,004–24,446,360 / 24,513,408–24,513,680):
  `LogglySink`, `toggleLogglySink@iQLogger`, `setupLogglySink`,
  `directUploadLogEntry`, `uploadTemporaryFiles`, `waitForUpload`,
  `getLogFiles`, `LogglySink::SpamFilter`; `SCENE.exe` exports/imports
  `toggleLogglySink@iQLogger` (file offset 3,563,011) and `SCENEUsageData\`
  (file offset 2,578,552).
- `FARO.SCENE.LicensingTool.exe`: `get_LogglyConsent`, `set_LogglyConsent`,
  `LogglyConsent` (UTF-16LE strings, offsets 22,928–24,356); the standalone
  tool has an explicit consent property for Loggly.
- InTouch Licensing Service and Manager ship
  `Serilog.Sinks.Loggly 5.4.0`, `loggly-csharp 4.6.1.92`,
  `loggly-csharp-config 4.6.1.92` (`*.deps.json`, e.g. `FARO Licensing
  Manager.deps.json` lines 101–105) and `Loggly.Config.dll` /
  `Loggly.dll` with default `logs-01.loggly.com` and `https://{0}.loggly.com/`.
- `hasplm.ini` sets `collect_usage_data = 0` and `usage_data_event_type = 0`
  (Sentinel runtime telemetry disabled in this installation).
- **Whether Loggly/usage upload is enabled by default in SCENE is unknown**
  (consent/settings not resolved in this pass); no data is sent by this
  analysis.

## 8. Evidence and limitations

| Item | Detail |
|---|---|
| String scan | `evidence/raw/network-strings-2027.json` — `target`, `scan`, `hits`, `url_summary`, `host_summary`, `interesting`, `limitations` |
| Decompilation | `evidence/raw/zword-scene-2027-decompile-0x140019ef0.txt` (`CAppApp::slot_22`, contains `newVersions.json` string reference), `…-0x1400bf260.txt` (startup license gate), `…-0x140031ab0.txt` (classic license check / `DlgLicenseManager`), `…-0x1400b1eb0.txt` (license dialog JS update) |
| Scan coverage | 223 files / 155,772,783 B; 4,733 exclusions (models `.onnx/.gguf`, `libcef.dll` 285 MB, `opencv_world4.dll`, `PhotoCore.ComputeEngine.dll`, `resources*.dat`, PDFs, etc.); `aiserver\ailib.dll` only first 40 MiB |
| Important limits | Literal strings only; composed/encrypted/compressed URLs and `resources*.dat` not recovered; absence of a string is not absence of capability; binary offsets are byte offsets, text offsets are 1-based line numbers; certificate-adjacent URL strings may have 1–2 trailing garbage bytes (e.g. `CPS0`); no REA/Zword xref used for most network hits |

## Unknowns / next probes

- Resolve the complete hostnames behind `https://core.api` and
  `https://v2.project.api` (static: inspect neighbouring bytes/structures in
  `iQLib.dll` and `HtmlResources` packs; runtime HTTP observation is out of
  scope).
- Find the caller of `sendUsageData.json` (`0x1402ae1d0`): Zword's partial
  reference index did not resolve it; probe with Ghidra xrefs / `search_bytes`
  for its VA or inspect `ServiceLib!SendUsageData`.
- Identify the full Sentry DSN/endpoint that `SentryUrl` and
  `crashHandlerV2.json` feed; check `crashhandler\CrashHandler.exe` and
  `CrashHandler::REMOTE_CONFIG_URL` symbol references.
- Determine default on/off state of update checking, usage upload, crash
  upload and Loggly consent from registry/config schemas and UI resources
  (static only); registry showed `EnableUpdateChecking` true→false in the
  snapshot diff (see `docs-rea/install-diff-2027.md`).
- Enumerate endpoints inside `HtmlResources\resources*.dat` / `.pak` if a
  static parser is added; currently excluded.
- Map the `http://license.faro.com:6780/flm/` FLM server role (licence
  manager/flex? strings around `FARO.SCENE.LicensingTool.exe` offset 26,467
  and auto-update strings) without contacting it.
- Check whether the Mapbox `pk.` token is intended to be public client-side
  configuration or a reusable credential; record only, no probing.
