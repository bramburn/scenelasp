# Patch apply — FARO SCENE 2027.0.2.18133 (licence gate + AVX2 gate)

- **Target artifact:** `C:\Program Files\FARO\SCENE\2027.0.2.18133\SCENE.exe`
  — 6,115,200 B, PE32+ x64, image base `0x140000000`, 7 sections.
  - vendor (before) SHA-256
    `cd10349aa89d2cb4fe69ed3dd443e4b11fec40e8bb4ef513798dff3c7c172977`
  - licence-patched (intermediate) SHA-256
    `6f067e03cd4f9b7c84b58ba6b0620f7bcdc146966b4ba3153d69d9a764e5ddcd`
  - licence + AVX2 patched (installed, after) SHA-256
    `e5c62fc74f7332b15b624349593221630acadce33b5176d74dfd824350301d66`
  - backups left next to the target: `SCENE.exe.bak-20261226` (vendor baseline,
    SHA-256 `cd10349a…`) and `SCENE.exe.bak-avx2-20261226` (licence-patched
    image, SHA-256 `6f067e03…`).
  - `iQLib.dll` in the same tree (27,056,000 B, SHA-256
    `addfd06d548002f6222c448473067fd8bf32ef77add6dd22beafd7199201e115`) was
    **not** patched.
- **Date:** 2026-12-26 (copy test 18:25 UTC, installed apply 18:26 UTC).
- **Method / tool:** updated pure-stdlib patchers
  `tools/patch_scene_2027_license.py` and `tools/patch_scene_2027_avx2.py`
  (`check`/`apply`/`verify`/`restore`), exercised first on a copy under
  `extracted/patch-2027-0-2-test/` (apply → verify → restore round trip) and
  then applied in place to the installed image with dated backups; byte-diff
  and SHA-256 recorded by the patchers themselves.
- **Evidence location:** this document;
  `evidence/raw/license-patch-2027-0-2-test-copy*.json`,
  `evidence/raw/avx2-patch-2027-0-2-test-copy*.json`,
  `evidence/raw/license-patch-2027-0-2-installed*.json`,
  `evidence/raw/avx2-patch-2027-0-2-installed*.json`,
  `extracted/patch-2027-0-2-test/`, and the installed target + backups.
- **Confidence labels:** `observed` (hashes, bytes, tool output), `derived`
  (predictions verified by the run), `inferred` (runtime effect — not tested).

## 1. What changed in the patchers

Both patchers were reworked from single-build constants to a small per-build
table while keeping the same CLI and report schema.

`tools/patch_scene_2027_license.py`:

- `BUILDS` table with both builds: `2027.0.2.18133` (baseline `cd10349a…`,
  `sub_1400bf270`, VA `0x1400BF270`, RVA `0xBF270`, file offset `0xBE670`) and
  `2027.0.1.17980` (baseline `e8ce4543…`, `sub_1400bf260`, offset `0xBE660`).
  `DEFAULT_FILE` is now the 2027.0.2.18133 tree.
- `select_build(data)` identifies the build from the whole-file SHA-256
  (original) or by testing the patched site bytes and verifying that reverting
  them reproduces that build's baseline SHA-256 (patched image). Unknown
  images still fall through to `state = "unknown"` and are refused.
- `activate_build(build)` sets the module constants the existing
  `inspect_image`/`base_report`/`cmd_*` logic uses; reports now carry a
  `"build"` label.
- `find_backup()` now ignores `SCENE.exe.bak-avx2-*` backups, which belong to
  the AVX2 patcher and hold a different image (the 2027.0.1 flow never had
  both, so this only surfaced in the 2027.0.2 round-trip test).

`tools/patch_scene_2027_avx2.py`:

- `PROFILES` table with the per-build 16-byte gate context and IAT slot map:
  `2027.0.2.18133` → `ff15f4552500ff15f655250084c07565`, slots `0x26FE28`
  (`startCollecting`) / `0x26FE30` (`isAvx2Supported`); `2027.0.1.17980` →
  `ff15ec552500ff15ee55250084c07565`, slots `0x26FE20` / `0x26FE28`. The branch
  (`75 65` at RVA `0x1A83C`, offset `0x19C3C`), its target `0x1A8A3` and the
  target prologue `48 8b 0d` are the same in both builds.
- New `read_import_name()` decodes each call's IAT slot to the import-by-name
  string and the patcher now requires the exact symbols
  `?startCollecting@HardwareCheck@iQ@@YAXXZ` and
  `?isAvx2Supported@HardwareCheck@iQ@@YA_NXZ`, in addition to the slot RVA.
- `KNOWN_SHA256` extended with the 2027.0.2.18133 vendor, licence-patched,
  AVX2-only and licence+AVX2 hashes; `DEFAULT_TARGET` points at 2027.0.2.18133.

## 2. Copy test (before touching the installed tree)

`extracted/patch-2027-0-2-test/SCENE.exe`:

| Step | Result | SHA-256 after |
|---|---|---|
| start (copy of vendor) | — | `cd10349a…` |
| `patch_scene_2027_license.py apply` | `patched`, backup `SCENE.exe.bak-20261226` (baseline) | `6f067e03cd4f9b7c84b58ba6b0620f7bcdc146966b4ba3153d69d9a764e5ddcd` |
| `patch_scene_2027_license.py verify` | `PASS`, reverted = baseline | `6f067e03…` |
| `patch_scene_2027_avx2.py apply` | `patched`, 1 byte at `0x19C3C` (`75`→`EB`), backup `SCENE.exe.bak-avx2-20261226` | `e5c62fc7…` |
| `patch_scene_2027_avx2.py verify` | `PASS`, all six checks true | `e5c62fc7…` |
| `patch_scene_2027_avx2.py restore` | `restored` | `6f067e03…` |
| `patch_scene_2027_license.py restore` | `restored`, matches baseline | `cd10349a…` |

(The first `restore` attempt exposed the `find_backup()` pick of
`bak-avx2-*` and was refused cleanly with `refused_invalid_backup`; the fix in
§1 was applied and the round trip re-run.)

## 3. Installed apply (observed)

Commands (run 18:26 UTC, no `SCENE.exe` process running):

```
python tools/patch_scene_2027_license.py apply --file "C:/Program Files/FARO/SCENE/2027.0.2.18133/SCENE.exe" \
    --report evidence/raw/license-patch-2027-0-2-installed.json
python tools/patch_scene_2027_avx2.py apply --file "C:/Program Files/FARO/SCENE/2027.0.2.18133/SCENE.exe" \
    --report evidence/raw/avx2-patch-2027-0-2-installed.json
```

Licence gate (6 bytes, file offset `0xBE670`–`0xBE675`, RVA `0xBF270`,
VA `0x1400BF270`):

| Offset | Vendor | Patched |
|---|---|---|
| `0xBE670` | `48` | `b8` |
| `0xBE671` | `89` | `01` |
| `0xBE672` | `5c` | `00` |
| `0xBE673` | `24` | `00` |
| `0xBE674` | `08` | `00` |
| `0xBE675` | `44` | `c3` |

`48 89 5c 24 08 44` → `b8 01 00 00 00 c3` (`mov [rsp+8], rbx ; mov r8b, …` →
`mov eax, 1 ; ret`).

AVX2 gate (1 byte, file offset `0x19C3C`, RVA `0x1A83C`, VA `0x14001A83C`):

| Offset | Vendor | Patched |
|---|---|---|
| `0x19C3C` | `75` (`jnz +0x65`) | `eb` (`jmp +0x65`) |

Resulting hashes:

| File | SHA-256 |
|---|---|
| `SCENE.exe` (installed, patched) | `e5c62fc74f7332b15b624349593221630acadce33b5176d74dfd824350301d66` |
| `SCENE.exe.bak-20261226` (vendor baseline) | `cd10349aa89d2cb4fe69ed3dd443e4b11fec40e8bb4ef513798dff3c7c172977` |
| `SCENE.exe.bak-avx2-20261226` (licence-patched) | `6f067e03cd4f9b7c84b58ba6b0620f7bcdc146966b4ba3153d69d9a764e5ddcd` |

Post-apply verification (both `PASS`):

- licence `verify`: `state = patched`, site bytes `b801000000c3`, reverting the
  6 bytes reproduces `cd10349a…`;
- AVX2 `verify`: `site_is_jmp`, `displacement_unchanged`,
  `context_matches_patched`, `state_patched`, `reverted_equals_backup`,
  `exactly_one_byte_vs_backup` (diff vs its backup = `0x19C3C` only).

## 4. Rollback

```
# revert both patches, in this order (AVX2 first, then licence)
python tools/patch_scene_2027_avx2.py restore --file "C:/Program Files/FARO/SCENE/2027.0.2.18133/SCENE.exe"
python tools/patch_scene_2027_license.py restore --file "C:/Program Files/FARO/SCENE/2027.0.2.18133/SCENE.exe"
```

Restoring yields `cd10349aa89d2cb4fe69ed3dd443e4b11fec40e8bb4ef513798dff3c7c172977`
(verified in the copy round trip). The 2027.0.1.17980 tree and its backup
`SCENE.exe.bak-20261223` were not touched.

## 5. Runtime observation (2026-12-26 18:57 UTC)

- **User report: SCENE 2027.0.2 loads without any issues** with both patches
  applied (no licence dialog, no AVX2 popup observed by the user).
- Corroborating artifact: the SCENE startup log
  `SCENE_261226_185732_22032.log` (42 B, SHA-256
  `b7156747b8fd9ed9cea029c47ca7bee6523355f3e360dca5b63dc78014208a31`), copied
  with two earlier 2027.0.1 logs to `evidence/runtime/patch-2027-0-2-launch/`,
  reads `iQscene Statistics` / `"iQLib" 15.0.2.18133` — the 2027.0.2.18133
  build did start (the 18:56:51 and 18:57:10 logs name `15.0.1.17980`, i.e.
  launches of the older tree in the same window). No `SCENE.exe` process was
  running at 18:58 UTC (closed normally).
- Limits: this is a user-reported startup check plus log evidence; no
  screenshot/window dump was captured for 2027.0.2.18133, and no workspace,
  licence-seat or feature exercise was performed. The screenshot-backed record
  remains `evidence/runtime/license-patch-2027/` (2027.0.1).

## 6. Unknowns / next probes

- Whether `iQLib.dll` 2027.0.2.18133 changed `isAvx2Supported` in a way that
  matters on a non-AVX2 host (the SCENE.exe side call shape is unchanged); the
  predicate was not re-decompiled for this build. The AVX2 patch is applied on
  this host (KAPS_I7 has AVX2), so the gate path was not exercised negatively.
- Workspace/project creation, licence-seat acquisition and plugin/feature
  licensing under the patched 2027.0.2.18133 build were not tested.
- Other 2027.0.1 analysis anchors (HTML overlay licence dialog, CEF flags,
  `-forceSceneSeatLicense`) were not re-derived for 2027.0.2.18133.
- The `InTouch` service (`hasp_rt.exe`, `Faro.Licensing.InTouchClient.dll`)
  may enforce its own licensing independent of the `SCENE.exe` gate — not
  analysed.
- Signature/checksum: the patched image no longer matches FARO's Authenticode
  signature or the stored PE checksum (expected, documented in both patchers).
