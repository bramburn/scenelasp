#requires -Version 5.1
<#
  Install snapshot: registry exports + targeted system dumps + filesystem inventories.
  Usage: powershell -NoProfile -ExecutionPolicy Bypass -File snapshot.ps1 -Label before
#>
param(
  [Parameter(Mandatory=$true)][string]$Label,
  [string]$Root = 'C:\Users\nitr0\install-snapshots\scene',
 [string]$InstallerPath = ''
)

$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'
$out = Join-Path $Root $Label
$regDir = Join-Path $out 'reg'
$fsDir  = Join-Path $out 'fs'
$sysDir = Join-Path $out 'sys'
foreach ($d in @($out,$regDir,$fsDir,$sysDir)) { New-Item -ItemType Directory -Force -Path $d | Out-Null }

$utf8 = New-Object System.Text.UTF8Encoding($false)
function Write-Utf8([string]$path, [string]$text) {
  [System.IO.File]::WriteAllText($path, $text, $utf8)
}

$t0 = [DateTime]::UtcNow
"[$Label] snapshot start (UTC): $($t0.ToString('o'))"

# ---------- 1. Metadata ----------
$instSha = ''; $instSize = ''
if ($InstallerPath -and (Test-Path -LiteralPath $InstallerPath)) {
 $instSha = (Get-FileHash -Algorithm SHA256 -LiteralPath $InstallerPath).Hash
 $instSize = (Get-Item -LiteralPath $InstallerPath).Length
}
$meta = [ordered]@{
  label            = $Label
  started_utc      = $t0.ToString('o')
  computer         = $env:COMPUTERNAME
  user             = $env:USERNAME
  user_sid         = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
  is_admin         = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
  ps_version       = $PSVersionTable.PSVersion.ToString()
  os               = (Get-CimInstance Win32_OperatingSystem | Select-Object Caption,Version,BuildNumber,OSArchitecture,InstallDate | ForEach-Object { "$($_.Caption) | $($_.Version) | build $($_.BuildNumber) | $($_.OSArchitecture) | installed $($_.InstallDate)" })
  tz               = (Get-TimeZone | ForEach-Object { "$($_.Id) ($($_.BaseUtcOffset))" })
  free_bytes_C     = (Get-PSDrive C).Free
 installer_path = $InstallerPath
 installer_sha256 = $instSha
  installer_size   = $instSize
}
($meta.GetEnumerator() | ForEach-Object { "$($_.Key)=$($_.Value)" }) -join "`r`n" | Set-Content -Path (Join-Path $out 'metadata.txt') -Encoding UTF8

# ---------- 2. Registry exports ----------
$exports = @(
  @{ hive='HKLM'; key='HKLM\SOFTWARE';  file='HKLM_SOFTWARE.reg' },
  @{ hive='HKLM'; key='HKLM\SYSTEM';    file='HKLM_SYSTEM.reg' },
  @{ hive='HKLM'; key='HKLM\SAM';       file='HKLM_SAM.reg' },
  @{ hive='HKLM'; key='HKLM\SECURITY';  file='HKLM_SECURITY.reg' },
  @{ hive='HKLM'; key='HKLM\HARDWARE';  file='HKLM_HARDWARE.reg' },
  @{ hive='HKLM'; key='HKLM\BCD00000000'; file='HKLM_BCD00000000.reg' },
  @{ hive='HKCU'; key='HKCU';           file='HKCU.reg' },
  @{ hive='HKCR'; key='HKCR';           file='HKCR.reg' },
  @{ hive='HKU';  key='HKU';            file='HKU.reg' },
  @{ hive='HKCC'; key='HKCC';           file='HKCC.reg' }
)
$regLog = New-Object System.Collections.Generic.List[string]
foreach ($e in $exports) {
  $dest = Join-Path $regDir $e.file
  $msg = & reg.exe export $e.key $dest /y 2>&1 | Out-String
  $size = if (Test-Path -LiteralPath $dest) { (Get-Item -LiteralPath $dest).Length } else { 0 }
  $regLog.Add("$($e.key) -> $($e.file) exit=$LASTEXITCODE size=$size $($msg.Trim())")
  "  reg export $($e.key): exit=$LASTEXITCODE size=$size"
}
Write-Utf8 (Join-Path $regDir 'export_log.txt') ($regLog -join "`r`n")

# ---------- 3. Targeted registry/system dumps ----------
$queries = [ordered]@{
  'uninstall_HKLM_64.txt'     = 'HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall'
  'uninstall_HKLM_32.txt'     = 'HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall'
  'uninstall_HKCU.txt'        = 'HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall'
  'uninstall_HKCU_32.txt'     = 'HKCU\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall'
  'runkeys.txt'               = @(
      'HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Run',
      'HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce',
      'HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Run',
      'HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\RunOnce',
      'HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Run',
      'HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\RunOnce',
      'HKCU\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer\Run'
    )
}
foreach ($q in $queries.GetEnumerator()) {
  $buf = New-Object System.Collections.Generic.List[string]
  if ($q.Value -is [array]) {
    foreach ($k in $q.Value) {
      $buf.Add("===== $k =====")
      $buf.Add((& reg.exe query $k /s 2>&1 | Out-String))
    }
  } else {
    $buf.Add((& reg.exe query $q.Value /s 2>&1 | Out-String))
  }
  Write-Utf8 (Join-Path $sysDir $q.Key) ($buf -join "`r`n")
}
"  targeted registry dumps done"

# services list (names + ImagePath via registry, fast)
$svcBuf = New-Object System.Collections.Generic.List[string]
try {
  $svcRoot = Get-ChildItem 'HKLM:\SYSTEM\CurrentControlSet\Services' -ErrorAction Stop
  foreach ($s in $svcRoot) {
    $p = Get-ItemProperty $s.PSPath -ErrorAction SilentlyContinue
    $svcBuf.Add(("$($s.PSChildName)`t$($p.ImagePath)`t$($p.Type)`t$($p.Start)"))
  }
} catch { $svcBuf.Add("ERROR: $($_.Exception.Message)") }
Write-Utf8 (Join-Path $sysDir 'services_registry.txt') (($svcBuf | Sort-Object) -join "`r`n")

& sc.exe query state= all | Out-File -FilePath (Join-Path $sysDir 'sc_query_all.txt') -Encoding UTF8
& driverquery.exe /v /fo CSV | Out-File -FilePath (Join-Path $sysDir 'driverquery.csv') -Encoding UTF8
& schtasks.exe /query /fo CSV /v | Out-File -FilePath (Join-Path $sysDir 'scheduled_tasks.csv') -Encoding UTF8
& netsh.exe advfirewall firewall show rule name=all | Out-File -FilePath (Join-Path $sysDir 'firewall_rules.txt') -Encoding UTF8

# tasks folder files
$taskList = @()
try {
  $taskList = Get-ChildItem 'C:\Windows\System32\Tasks' -Recurse -Force -ErrorAction SilentlyContinue | ForEach-Object { "$($_.FullName)`t$($_.Length)`t$($_.LastWriteTimeUtc.ToString('o'))" }
} catch {}
Write-Utf8 (Join-Path $sysDir 'tasks_folder.txt') (($taskList | Sort-Object) -join "`r`n")

# environment
$envBuf = New-Object System.Collections.Generic.List[string]
$envBuf.Add('===== MACHINE =====')
$m = [Environment]::GetEnvironmentVariables('Machine'); ($m.Keys | Sort-Object | ForEach-Object { $envBuf.Add("$($_)=$($m[$_])") })
$envBuf.Add('===== USER =====')
$u = [Environment]::GetEnvironmentVariables('User'); ($u.Keys | Sort-Object | ForEach-Object { $envBuf.Add("$($_)=$($u[$_])") })
$envBuf.Add('===== PATH (process) ====='); $envBuf.Add($env:Path)
Write-Utf8 (Join-Path $sysDir 'environment.txt') ($envBuf -join "`r`n")

# hosts file
if (Test-Path 'C:\Windows\System32\drivers\etc\hosts') { Copy-Item 'C:\Windows\System32\drivers\etc\hosts' (Join-Path $sysDir 'hosts.txt') -Force }

# certificates
$certBuf = New-Object System.Collections.Generic.List[string]
foreach ($store in @('Root','CA','AuthRoot','TrustedPublisher','My','TrustedPeople','Disallowed')) {
  $certBuf.Add("===== LocalMachine\$store =====")
  try {
    Get-ChildItem -Path "Cert:\LocalMachine\$store" -ErrorAction SilentlyContinue |
      Sort-Object Thumbprint |
      ForEach-Object { $certBuf.Add("$($_.Thumbprint)`t$($_.Subject)`t$($_.NotAfter.ToString('o'))") }
  } catch { $certBuf.Add("ERROR: $($_.Exception.Message)") }
  $certBuf.Add("===== CurrentUser\$store =====")
  try {
    Get-ChildItem -Path "Cert:\CurrentUser\$store" -ErrorAction SilentlyContinue |
      Sort-Object Thumbprint |
      ForEach-Object { $certBuf.Add("$($_.Thumbprint)`t$($_.Subject)`t$($_.NotAfter.ToString('o'))") }
  } catch { $certBuf.Add("ERROR: $($_.Exception.Message)") }
}
Write-Utf8 (Join-Path $sysDir 'certificates.txt') ($certBuf -join "`r`n")

# processes + services state
Get-Process | Sort-Object Name,Id | Select-Object Name,Id,Path | ConvertTo-Csv -NoTypeInformation |
  Set-Content -Path (Join-Path $sysDir 'processes.csv') -Encoding UTF8
Get-Service | Sort-Object Name | Select-Object Name,Status,StartType | ConvertTo-Csv -NoTypeInformation |
  Set-Content -Path (Join-Path $sysDir 'services_state.csv') -Encoding UTF8

# text-file summary of installed apps (for quick grepping)
$appBuf = New-Object System.Collections.Generic.List[string]
foreach ($qk in @(
  'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*',
  'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*',
  'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\*',
  'HKCU:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\*')) {
  foreach ($it in (Get-ItemProperty $qk -ErrorAction SilentlyContinue)) {
    $appBuf.Add(("$($it.DisplayName)`t$($it.DisplayVersion)`t$($it.Publisher)`t$($it.InstallLocation)`t$($it.PSChildName)"))
  }
}
Write-Utf8 (Join-Path $sysDir 'installed_apps.tsv') ((($appBuf | Sort-Object -Unique)) -join "`r`n")

"  system dumps done"

# ---------- 4. Filesystem inventories ----------
function Export-Tree {
  param([string]$RootPath, [string]$OutFile, [switch]$TopOnly)
  $sw = New-Object System.IO.StreamWriter($OutFile, $false, $utf8, 1048576)
  if (-not (Test-Path -LiteralPath $RootPath)) { $sw.WriteLine("MISSING`t$RootPath"); $sw.Close(); return 0 }
  $count = 0L
  $rootInfo = New-Object System.IO.DirectoryInfo($RootPath)
  $sw.WriteLine("D`t$($rootInfo.FullName)`t$($rootInfo.LastWriteTimeUtc.ToString('o'))")
  $stack = New-Object System.Collections.Stack
  $stack.Push($rootInfo)
  while ($stack.Count -gt 0) {
    $d = $stack.Pop()
    $subs = $null; $files = $null
    try { $subs = $d.GetDirectories() } catch { $subs = $null }
    try { $files = $d.GetFiles() } catch { $files = $null }
    if ($files) {
      foreach ($f in $files) {
        $sw.WriteLine("F`t$($f.FullName)`t$($f.Length)`t$($f.LastWriteTimeUtc.ToString('o'))")
        $count++
      }
    }
    if ($subs) {
      foreach ($s in $subs) {
        $sw.WriteLine("D`t$($s.FullName)`t$($s.LastWriteTimeUtc.ToString('o'))")
        $count++
        if (-not $TopOnly) { $rp = $false; try { $rp = (($s.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0) } catch {}; if (-not $rp) { $stack.Push($s) } }
      }
    }
  }
  $sw.Close()
  return $count
}

$trees = @(
  @{ path='C:\Program Files';                                          file='ProgramFiles.tsv' },
  @{ path='C:\Program Files (x86)';                                    file='ProgramFiles_x86.tsv' },
  @{ path='C:\ProgramData';                                            file='ProgramData.tsv' },
  @{ path="$env:LOCALAPPDATA";                                         file='LocalAppData.tsv' },
  @{ path="$env:APPDATA";                                              file='RoamingAppData.tsv' },
  @{ path="$env:USERPROFILE\Documents";                                file='UserDocuments.tsv' },
  @{ path="$env:USERPROFILE\Desktop";                                  file='UserDesktop.tsv' },
  @{ path="$env:USERPROFILE\Downloads";                                file='UserDownloads_top.tsv'; top=$true },
  @{ path='C:\Users\Public';                                           file='Public.tsv' },
  @{ path='C:\Windows\System32\drivers';                               file='System32_drivers.tsv' },
  @{ path='C:\Windows\System32\DriverStore\FileRepository';            file='DriverStore_FileRepository.tsv' },
  @{ path='C:\Windows\Installer';                                      file='Windows_Installer.tsv' },
  @{ path='C:\Windows\SysWOW64';                                       file='SysWOW64.tsv' },
  @{ path='C:\Windows\System32';                                       file='System32_top.tsv'; top=$true },
  @{ path='C:\Windows';                                                file='Windows_top.tsv'; top=$true },
  @{ path='C:\';                                                       file='C_top.tsv'; top=$true },
  @{ path="$env:USERPROFILE";                                          file='UserProfile_top.tsv'; top=$true }
)
foreach ($t in $trees) {
  $dest = Join-Path $fsDir $t.file
  $n = Export-Tree -RootPath $t.path -OutFile $dest -TopOnly:$t.top
  "  fs $($t.path) -> $($t.file) ($n entries)"
}

# registry-referenced file probes: common HASP/Sentinel/FARO spots (record existence now)
$probe = New-Object System.Collections.Generic.List[string]
$probePaths = @(
  'C:\Windows\System32\drivers\aksdf.sys','C:\Windows\System32\drivers\hardlock.sys',
  'C:\Windows\System32\drivers\haspflt.sys','C:\Windows\System32\drivers\aksfridge.sys',
  'C:\Windows\System32\drivers\aksdfp.sys','C:\Windows\System32\drivers\marshall.sys',
  'C:\Windows\System32\hasp_windows_x64_79264.dll','C:\Windows\System32\hasp_windows_x64_79264.dll',
  'C:\Windows\SysWOW64\hasp_windows_x86_79264.dll',
  'C:\Windows\System32\hasplms.exe','C:\Windows\System32\aksusb.dll',
  'C:\Program Files\Common Files\Aladdin Shared','C:\Program Files (x86)\Common Files\Aladdin Shared',
  'C:\Program Files\Common Files\SafeNet Sentinel','C:\Program Files (x86)\Common Files\SafeNet Sentinel',
  'C:\Program Files\Common Files\Thales','C:\Program Files (x86)\Common Files\Thales',
  'C:\Program Files\FARO','C:\Program Files (x86)\FARO','C:\ProgramData\FARO','C:\ProgramData\Aladdin','C:\ProgramData\SafeNet Sentinel',
  'C:\Windows\System32\drivers\aksclass.sys'
)
foreach ($pp in $probePaths) {
  if (Test-Path -LiteralPath $pp) { $it = Get-Item -LiteralPath $pp; $probe.Add("PRESENT`t$pp`t$($it.Length)`t$($it.LastWriteTimeUtc.ToString('o'))") }
  else { $probe.Add("ABSENT`t$pp") }
}
Write-Utf8 (Join-Path $out 'vendor_paths_probe.txt') ($probe -join "`r`n")

# manifest of snapshot itself
$files = Get-ChildItem -Path $out -Recurse -File | Sort-Object FullName
$manifest = $files | ForEach-Object { "$($_.Length)`t$([System.IO.FileInfo]::new($_.FullName).FullName)`t$($_.LastWriteTimeUtc.ToString('o'))" }
Write-Utf8 (Join-Path $out 'snapshot_manifest.tsv') ($manifest -join "`r`n")

$t1 = [DateTime]::UtcNow
"[$Label] done: $($files.Count) files, $([math]::Round(($t1-$t0).TotalSeconds,1))s, snapshot at $out"
