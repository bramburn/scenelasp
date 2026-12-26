# Patcher re-check — FARO SCENE 2027.0.2.18133 (licence gate + AVX2 gate)

- **Target artifact:** `C:\Program Files\FARO\SCENE\2027.0.2.18133\SCENE.exe`
  — 6,115,200 B, PE32+ x64, image base `0x140000000`, 7 sections,
  SHA-256 `cd10349aa89d2cb4fe69ed3dd443e4b11fec40e8bb4ef513798dff3c7c172977`
  (unpatched vendor image, installed 2026-12-26 by the online installer — see
  [`install-diff-2027-0-2.md`](install-diff-2027-0-2.md)).
  `iQLib.dll` in the same tree: 27,056,000 B, SHA-256
  `addfd06d548002f6222c448473067fd8bf32ef77add6dd22beafd7199201e115`
  (2027.0.1: 27,059,072 B, `5b42c667…`).
- **Date:** 2026-12-26 (checks run 17:56–17:59 UTC).
- **Method / tool:** `python tools/patch_scene_2027_license.py check --file …`
  and `python tools/patch_scene_2027_avx2.py check --file …` against the new
  tree, plus read-only Zword 0.2.3 (`find-string`, `callers`) and a read-only
  Python PE/byte check (section table walk, IAT thunk-name decode, in-memory
  candidate-hash computation). **Nothing was written**: both patchers refused
  the build, no backup files were created, the install tree is untouched.
- **Evidence location:** `evidence/raw/license-check-2027-0-2.json`,
  `evidence/raw/avx2-check-2027-0-2.json`,
  `evidence/raw/patch-recheck-2027-0-2.json`,
  `evidence/raw/snapshot-diff-2027-0-2.json`.
- **Confidence labels:** `observed` (tool output / bytes read), `derived`
  (candidate hashes computed from observed bytes), `inferred` (reasoning).

## 1. Result summary

| Patcher | `check` on 2027.0.2.18133 | Verdict |
|---|---|---|
| `tools/patch_scene_2027_license.py` | `state = "unknown"` | **refuses**: pinned baseline SHA-256 `e8ce4543…` and the pinned 6-byte prologue at file offset `0xbe660` (`5000a302000f` found) do not match. The gate itself **still exists**, shifted +0x10. |
| `tools/patch_scene_2027_avx2.py` | `result = "refused_unknown_build"` | **refuses**: 16-byte context differs only in the two RIP-relative IAT displacements (`ff15 f4 55 25 00` / `ff15 f6 55 25 00` instead of `ec 55` / `ee 55`). Gate, branch bytes `75 65`, and branch-target prologue `48 8b 0d` are **identical**. |

Neither patch was applied at the time of this re-check. **Follow-up
(2026-12-26 18:26 UTC):** both patchers were updated for the 2027.0.2.18133
build, copy-tested and applied — see
[`patch-apply-2027-0-2.md`](patch-apply-2027-0-2.md).

## 2. Licence gate (`iQ::startupLicenseGate`)

- Zword `find-string "startupLicenseGate"` on the new image returns one string
  `iQ::startupLicenseGate` at `0x140286b68` (2027.0.1: `0x140286b48`), referenced
  by the function at **`0x1400bf270`** (2027.0.1: `0x1400bf260`) — `observed`.
- Zword `callers 0x1400bf270` → exactly **one** caller:
  `sub_140017c40` at call site `0x140017cd0` — identical caller address and call
  site to the 2027.0.1 build (`observed`). The surrounding call chain from
  `docs-rea/scene-exe-deepdive-2027.md` §2 is therefore unchanged in shape.
- Address mapping: VA `0x1400bf270` → RVA `0xbf270` → file offset **`0xbe670`**
  (`.text` RVA `0x1000`, raw pointer `0x400`), i.e. **old offset + 0x10**
  (`observed`).
- Site bytes at `0xbe670`: `48 89 5c 24 08 44` — **the same 6-byte prologue**
  `mov [rsp+8], rbx ; mov r8b, …` the patcher expects (`observed`). So the
  6-byte patch `b8 01 00 00 00 c3` (`mov eax,1 ; ret`) is still applicable once
  the locator is updated.
- In-memory candidate hash (`derived`, not written):
  new vendor + those 6 bytes at `0xbe670` =
  `6f067e03cd4f9b7c84b58ba6b0620f7bcdc146966b4ba3153d69d9a764e5ddcd`;
  reverting the 6 bytes reproduces
  `cd10349aa89d2cb4fe69ed3dd443e4b11fec40e8bb4ef513798dff3c7c172977`.

Required changes to `tools/patch_scene_2027_license.py` (not yet made):

1. new baseline pair: `BASELINE_SHA256 = cd10349a…`, size unchanged (6,115,200);
2. `TARGET_VA = 0x1400BF270`, `TARGET_RVA = 0xBF270`,
   `EXPECTED_FILE_OFFSET = 0xBE670`;
3. `ORIGINAL_BYTES` / `PATCHED_BYTES` unchanged;
4. `DEFAULT_FILE` → `C:\Program Files\FARO\SCENE\2027.0.2.18133\SCENE.exe`;
5. keep the 2027.0.1 constants so the script can still check/restore the old
   tree, or add a `--build` selector (a site-driven locator that verifies the
   single-caller relationship would be cleaner than a second hash table, but the
   hash table is the smallest change).

## 3. AVX2 gate (`CAppApp::InitInstance` AVX2 popup)

Observed bytes at RVA `0x1A83C` / file offset `0x19C3C` (unchanged address):

```
0x19c2e ff 15 f4 55 25 00   call [rip+0x2555f4]  ; iQLib!HardwareCheck::startCollecting
0x19c34 ff 15 f6 55 25 00   call [rip+0x2555f6]  ; iQLib!HardwareCheck::isAvx2Supported
0x19c3a 84 c0               test al, al
0x19c3c 75 65               jnz  0x14001a8a3
0x19c3e 49 8b 45 00 49 8b cd ...              ; fallthrough = popup path
0x19ca3 48 8b 0d 3e 51 25 00                 ; branch target prologue (mov rcx,[rip+…])
```

- IAT thunk decode (derived from the import-name table): `0x26FE28` →
  `?startCollecting@HardwareCheck@iQ@@YAXXZ`, `0x26FE30` →
  `?isAvx2Supported@HardwareCheck@iQ@@YA_NXZ` (old build: `0x26FE20` /
  `0x26FE28`). `0x26FE20` is now `?getHardwareInfo@HardwareCheck@iQ@@…`,
  `0x26FE18` is `?check@HardwareCheck@iQ@@…` — the whole `HardwareCheck` IAT
  block is intact, just shifted **+0x8**.
- The branch instruction (`75 65`), its displacement (`+0x65` → `0x1A8A3`) and
  the target prologue (`48 8b 0d`) are byte-identical to 2027.0.1, so the
  1-byte `75` → `EB` patch is still correct at the same RVA; only the patcher's
  context signature and IAT constants are stale.

Required changes to `tools/patch_scene_2027_avx2.py` (not yet made):

1. `CONTEXT_ORIGINAL = ff15f4552500ff15f655250084c07565`,
   `CONTEXT_PATCHED = ff15f4552500ff15f655250084c0eb65`;
2. `IAT_START_COLLECTING = 0x26FE28`, `IAT_IS_AVX2_SUPPORTED = 0x26FE30`;
3. `KNOWN_SHA256` += new vendor `cd10349a…`, new licence-patched
   `6f067e03…`, new licence+avx2 `e5c62fc74f7332b15b624349593221630acadce33b5176d74dfd824350301d66`;
4. `DEFAULT_TARGET` → the 2027.0.2.18133 `SCENE.exe`.
   (Derived: avx2-only on the vendor image =
   `683d4ca48e5924b8d19c48079706b2294206616597c478a53489bd521aa360b8`.)

## 4. Notes and limits

- All candidate hashes in §2/§3 were computed **in memory**; no copy of the new
  image was written and no patch was applied, so they are `derived`, not
  `observed` on a file. Re-verify after applying to a copy.
- `iQLib.dll` changed too (size and hash above), so the AVX2 predicate
  `iQ::HardwareCheck::isAvx2Supported` should be re-confirmed before relying on
  it for a non-AVX2 host; the SCENE.exe-side call/`test al,al`/`jnz` shape is
  unchanged.
- `SCENE.exe` is otherwise a full rebuild relative to 2027.0.1 (2.9 M differing
  bytes), so **any other pinned offset** from the 2027.0.1 docs must be
  re-derived rather than reused.
- The previous 2027.0.1 tree is still installed with its applied patch and
  `SCENE.exe.bak-20261223`; the new patch work does not touch it.

## 5. Unknowns / next probes

- Whether updating both patchers and applying them to 2027.0.2.18133 still gives
  the same runtime behaviour (workspace opens, no licence dialog; AVX2 popup
  skipped). Needs the same bounded host launch procedure as
  `evidence/runtime/license-patch-2027/`, on a copy first.
- Whether other 2027.0.1 analysis anchors (CEF flag function, HTML overlay
  dialog, `-forceSceneSeatLicense` handler) kept their structure — not checked.
- Whether the new `InTouch` service / `hasp_rt.exe` adds a licence check the
  SCENE.exe gate no longer exercises — not analysed.
