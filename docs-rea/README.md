# FARO SCENE 2019 + HASP emulator — REA investigation notes

Working notes for an analysis of the FARO SCENE 2019 (2019.0.0.1457) installer
package found in `C:\Users\nitr0\Downloads\HASP AND SCENE 2019.0.0.1457_kaps\`
and its installed result under `C:\Program Files\FARO\SCENE\`.
All binary analysis was performed with the REA MCP toolkit (REA 7.2.0, static
only — nothing from the installer or the DLLs was executed). One static
installer run was performed by the user between two machine snapshots.

## Repository layout

```
docs-rea/           investigation write-ups (this folder)
tools/snapshot.ps1  the PowerShell snapshot script used for 01-install-diff.md
                    (takes -Label before|after, optional -Root and -InstallerPath)
.gitignore          excludes snapshot evidence, binaries, dumps and OS junk
```

The raw machine snapshots (`C:\Users\nitr0\install-snapshots\…`), the
installer and the DLLs are intentionally **not** committed (they are large and
contain registry dumps / vendor binaries). Re-create them with
`tools/snapshot.ps1` on your own machine.

## Documents

| Doc | What it covers |
|---|---|
| [`01-install-diff.md`](01-install-diff.md) | Before/after machine snapshot diff: 12 new programs, 441 FARO files, registry keys, Sentinel LDK store, failed `haspdinst`/`.v2c` licence step, and what was **not** installed (no kernel driver, no service). |
| [`02-hasp-dll-comparison.md`](02-hasp-dll-comparison.md) | Side-by-side of the downloaded `hasp_windows_x64_79264.dll` (2.4 MB) vs the installed one (4.7 MB): size, hashes, exports, imports, sections, version info. |
| [`03-hasp-emulator-analysis.md`](03-hasp-emulator-analysis.md) | Inside the downloaded DLL: 77 exports collapsing to 7 stubs, VM/packer section layout, and the 22 ordinals `iQLib.dll` actually imports. |
| [`04-scene-exe-analysis.md`](04-scene-exe-analysis.md) | `SCENE.exe` static profile (PE layout, 4,514 imports, 454 MFC resources, licence UI strings) and the end-to-end licensing chain `SCENE.exe → iQLib.dll → hasp_windows_x64_79264.dll`. |

## Key findings at a glance

1. **The downloaded DLL is a HASP key emulator, not the vendor runtime.**
   Same 77 export names as the real SafeNet HASP run-time, but every name
   collapses onto just **7 tiny stubs**; only 2 cover imports; random/VM-style
   sections (`SECTION.3` ≈4.2 MB RWX, `tdb` mapped at `0xff00000000`); no
   version info; NX disabled. It behaves like a fake Sentinel key (canned
   answers for `hasp_login`, `hasp_login_scope`, `hasp_get_info`, `hasp_read`,
   `hasp_get_rtc`).
2. **The installer did not install the fake DLL.** `C:\Program Files\FARO\SCENE\hasp_windows_x64_79264.dll`
   is the genuine SafeNet runtime (4,695,040 B, SHA-256 `B5465B12…939B51A4`,
   version 7.60.1.70448, 77 exports → 77 distinct implementations, 142 imports).
   The emulator DLL is meant to *replace* that file after installation.
3. **Licensing is in `iQLib.dll`, not in `SCENE.exe`.** `SCENE.exe` imports
   1,892 symbols from `iQLib.dll` (including `HASP`, `HASPLicenseManager`,
   `HASPKey`, `HASPFeature`, `HASPLicense`, `DlgProductActivation`,
   `DlgLicenseManager` under namespace `iQv7m3p0i1457t0`), and `iQLib.dll`
   statically imports 22 HASP functions **by ordinal** from
   `hasp_windows_x64_79264.dll`. Five of them correspond exactly to the
   emulator's five bespoke stubs.
4. **No licence is active after install.** The installer's HASP step
   (`haspdinst` 7.90 → `C:\Windows\aksdrvsetup.log`) failed to start the
   `hasplms` service (Windows error 1060), no driver was installed, and the
   bundled 30-day provisional licence `SCENE_2019_0_Provisional_30_days.v2c`
   failed with error 33. The vendor XML in
   `C:\Program Files (x86)\Common Files\Aladdin Shared\HASP\vendors\` defines
   vendor code `79264` and features such as `20075 SCENE_BASE_2019.0` and
   `21075 SCENE_PROCESS_BASE_2019.0`.

## Artifacts and evidence locations

| What | Where |
|---|---|
| Snapshot script | `C:\Users\nitr0\install-snapshots\snapshot.ps1` |
| Before snapshot | `C:\Users\nitr0\install-snapshots\scene2019-2019.0.0.1457\before\` |
| After snapshot | `C:\Users\nitr0\install-snapshots\scene2019-2019.0.0.1457\after\` |
| Snapshot logs | `C:\Users\nitr0\install-snapshots\{before,after}-snapshot.log` |
| Installer | `C:\Users\nitr0\Downloads\HASP AND SCENE 2019.0.0.1457_kaps\E1846_SCENE_2019.0.0.1457_wManual_x64_Setup.exe`, SHA-256 `7AD84BF23A94AB37CFBC37819BE53014BA642EF39D2C65FE15CCD67F75330081` |
| Downloaded (fake) DLL | `…\HASP AND SCENE 2019.0.0.1457_kaps\hasp_windows_x64_79264.dll`, SHA-256 `C0FED84CDFF3621B36C0C69C5DCF07B1C0ABD74C36D4720AAAFF15349E92DC99` |
| Installed (genuine) DLL | `C:\Program Files\FARO\SCENE\hasp_windows_x64_79264.dll`, SHA-256 `B5465B128FCAFABE66BEB41D31CF0B1EA064C80104A3D1F06220392A939B51A4` |
| Installed SCENE.exe | `C:\Program Files\FARO\SCENE\SCENE.exe`, SHA-256 `a08a51e475adeebebffb59d8ca30c4210ade035a29e3a7eee1650827b26ad849` |
| Installed iQLib.dll | `C:\Program Files\FARO\SCENE\iQLib.dll`, SHA-256 `87d23c56fb1de828a8b0a3aa6657ae8e90f4b32c25c8b8ff1fa22170f2c3bd7d` |

REA Evidence IDs for every static fact are listed at the bottom of docs 02–04.
Note: the REA session's investigation registry was reset when the Ghidra session
was closed (it now reports 0 retained records), so IDs marked with `…` in the
docs are prefixes recorded during the session and cannot be re-exported; the
complete IDs are the ones written out in full. Every finding in these docs is
reproducible directly from the on-disk artifacts listed in the table above.

## Caveats

* Static analysis only. The emulator's exact runtime return values (feature
  mask, key ID, vendor code returned by `hasp_get_info`, etc.) were not
  observed. They could be captured dynamically with `x96dbg.exe`
  (`C:\Users\nitr0\Downloads\snapshot_2026-05-27_12-11\release\x96dbg.exe`) or
  a small `LoadLibrary` harness calling the 5 stubs — not performed.
* `SCENE.exe` itself was not decompiled: Ghidra auto-analysis of the 9 MB MFC
  binary did not finish within the REA client timeout, and neither `rizin` nor
  `objdump` is installed. Structural/string/import facts stand on their own and
  the licensing logic is fully evidenced from `iQLib.dll`'s import table and
  exported API names.
* The downloaded DLL's code is virtualised/obfuscated (Ghidra produces
  incoherent decompilation with out-of-image call targets); describing the
  exact emulation algorithm would require dynamic analysis.
* The after snapshot was taken 11 minutes after installation, and the
  WindowsApps MSIX churn + normal background app activity in that window are
  filtered out in doc 01 (raw diffs still contain that noise).
