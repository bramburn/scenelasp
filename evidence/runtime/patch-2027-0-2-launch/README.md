# Runtime observation — SCENE 2027.0.2.18133 launches with both patches applied

- Date: 2026-12-26 18:57 UTC.
- Target: `C:\Program Files\FARO\SCENE\2027.0.2.18133\SCENE.exe`
  (patched: licence gate `0xBE670` 6 bytes, AVX2 gate `0x19C3C` 1 byte,
  SHA-256 `e5c62fc74f7332b15b624349593221630acadce33b5176d74dfd824350301d66`).
- Observation source: user report ("scene 2027.0.2 loads without any issues")
  plus the SCENE startup logs written to
  `C:\Users\nitr0\AppData\Local\Temp\SCENELogs\`, copied here unchanged.
- No screenshot or window dump was captured for this run; the 2027.0.1 launch
  evidence under `../license-patch-2027/` remains the screenshot-backed record.

## Startup logs (42 B each, CRLF, ASCII)

| File | Written | Content | SHA-256 |
|---|---|---|---|
| `SCENE_261226_185651_28404.log` | 18:56:51 | `iQscene Statistics` / `"iQLib" 15.0.1.17980` | `f384f6e90e10a5697a4359c3a0e677009e1e88a03c02e6cf05da877815bab967` |
| `SCENE_261226_185710_28536.log` | 18:57:10 | `iQscene Statistics` / `"iQLib" 15.0.1.17980` | `f384f6e90e10a5697a4359c3a0e677009e1e88a03c02e6cf05da877815bab967` |
| `SCENE_261226_185732_22032.log` | 18:57:32 | `iQscene Statistics` / `"iQLib" 15.0.2.18133` | `b7156747b8fd9ed9cea029c47ca7bee6523355f3e360dca5b63dc78014208a31` |

The first two logs name `iQLib 15.0.1.17980` (a launch of the older 2027.0.1
build in the same window); the third names `iQLib 15.0.2.18133` — the patched
2027.0.2.18133 build — so the new build is confirmed to have started.

## Limits

- Log lines only prove process startup reached the iQLib statistics write; they
  do not prove workspace creation, licence seat acquisition or feature tests.
- No `SCENE.exe` process was running at 18:58 UTC (checked via `tasklist`), i.e.
  the user closed the app normally.
