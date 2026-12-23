param(
    [string]$ExePath = 'C:\Program Files\FARO\SCENE\2027.0.1.17980\SCENE.exe',
    [string]$OutputDir = 'C:\dev\scenelasp\evidence\runtime\license-patch-2027',
    [int]$WaitSeconds = 15
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;
using System.Runtime.InteropServices;
public static class SceneWin32 {
    [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT rect);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
}
'@

if (-not (Test-Path -LiteralPath $ExePath)) { throw "Target not found: $ExePath" }
$exeFull = [System.IO.Path]::GetFullPath($ExePath)
if (-not (Test-Path -LiteralPath $OutputDir)) { [void](New-Item -ItemType Directory -Path $OutputDir -Force) }
$outFull = [System.IO.Path]::GetFullPath($OutputDir)
$progressPath = Join-Path $outFull 'launch-progress.log'
function Write-ProgressLog([string]$msg) {
    $line = "$(Get-Date -Format o) $msg"
    [System.IO.File]::AppendAllText($progressPath, $line + "`r`n")
}

$existing = @(Get-Process -Name 'SCENE' -ErrorAction SilentlyContinue)
if ($existing.Count -gt 0) { throw "SCENE.exe is already running (PID(s): $($existing.Id -join ', ')); refusing to launch a second copy." }

$sha = (Get-FileHash -LiteralPath $exeFull -Algorithm SHA256).Hash.ToLowerInvariant()
$start = Get-Date
$startUtc = $start.ToUniversalTime().ToString('o')
$logDir = Join-Path $env:TEMP 'SCENELogs'
Write-ProgressLog "start exe=$exeFull sha=$sha wait=$WaitSeconds"

$proc = Start-Process -FilePath $exeFull -WorkingDirectory ([System.IO.Path]::GetDirectoryName($exeFull)) -PassThru
$launchedPid = $proc.Id
Write-ProgressLog "launched pid=$launchedPid"

$mainHandle = [IntPtr]::Zero
$mainTitle = ''
$exited = $false
$deadline = (Get-Date).AddSeconds($WaitSeconds)
while ((Get-Date) -lt $deadline) {
    Start-Sleep -Milliseconds 500
    $tracked = Get-Process -Id $launchedPid -ErrorAction SilentlyContinue
    if ($null -eq $tracked) { $exited = $true; break }
    $tracked.Refresh()
    if ($tracked.MainWindowHandle -ne [IntPtr]::Zero) {
        $mainHandle = $tracked.MainWindowHandle
        $mainTitle = [string]$tracked.MainWindowTitle
    }
}
$observedAt = (Get-Date).ToUniversalTime().ToString('o')
Write-ProgressLog "observed handle=$($mainHandle.ToInt64()) title=$mainTitle exited=$exited"

$procRows = @()
$trackedProcs = @()
$allProcs = @(Get-Process -ErrorAction SilentlyContinue)
foreach ($q in $allProcs) {
    if ($q.ProcessName -notmatch '^(SCENE|libcef|FARO\.SCENE\.LicensingTool)') { continue }
    $path = $null
    $responding = $null
    $startTime = $null
    try { $path = $q.Path } catch { }
    try { $responding = $q.Responding } catch { }
    try { $startTime = $q.StartTime.ToUniversalTime().ToString('o') } catch { }
    $procRows += [pscustomobject]@{
        id = $q.Id
        name = $q.ProcessName
        path = $path
        main_window_handle = $q.MainWindowHandle.ToInt64()
        main_window_title = [string]$q.MainWindowTitle
        responding = $responding
        start_time = $startTime
    }
    $trackedProcs += $q.Id
}
Write-ProgressLog "tracked processes=$($trackedProcs -join ',')"

if ($mainHandle -ne [IntPtr]::Zero) {
    try { [void][SceneWin32]::SetForegroundWindow($mainHandle); Start-Sleep -Milliseconds 800 } catch { }
}
$shots = @()
try {
    $bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap($bounds.Width, $bounds.Height)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
    $fullPath = Join-Path $outFull 'screenshot-desktop.png'
    $bmp.Save($fullPath, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose()
    $shots += [pscustomobject]@{ kind = 'desktop'; path = $fullPath; bytes = (Get-Item -LiteralPath $fullPath).Length }
    if ($mainHandle -ne [IntPtr]::Zero) {
        $rect = New-Object SceneWin32+RECT
        if ([SceneWin32]::GetWindowRect($mainHandle, [ref]$rect)) {
            $w = [Math]::Max(1, $rect.Right - $rect.Left)
            $h = [Math]::Max(1, $rect.Bottom - $rect.Top)
            $wb = New-Object System.Drawing.Bitmap($w, $h)
            $wg = [System.Drawing.Graphics]::FromImage($wb)
            $wg.CopyFromScreen($rect.Left, $rect.Top, 0, 0, (New-Object System.Drawing.Size($w, $h)))
            $winPath = Join-Path $outFull 'screenshot-main-window.png'
            $wb.Save($winPath, [System.Drawing.Imaging.ImageFormat]::Png)
            $wg.Dispose(); $wb.Dispose()
            $shots += [pscustomobject]@{ kind = 'main_window'; path = $winPath; bytes = (Get-Item -LiteralPath $winPath).Length; rect = [ordered]@{ left = $rect.Left; top = $rect.Top; right = $rect.Right; bottom = $rect.Bottom } }
        }
    }
} catch {
    $shots += [pscustomobject]@{ kind = 'error'; message = $_.Exception.Message }
}
Write-ProgressLog "screenshots=$($shots.Count)"

$logItems = @()
foreach ($f in @(Get-ChildItem -LiteralPath $logDir -File -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -ge $start.AddSeconds(-2) } | Sort-Object LastWriteTime)) {
    $tail = @()
    try { $tail = @(Get-Content -LiteralPath $f.FullName -Tail 80 -ErrorAction Stop) } catch { $tail = @("read_error: $($_.Exception.Message)") }
    $logItems += [pscustomobject]@{ path = $f.FullName; length = $f.Length; last_write_time = $f.LastWriteTime.ToUniversalTime().ToString('o'); tail = $tail }
}
$faroData = Join-Path $env:LOCALAPPDATA 'FARO\SCENE\Data'
if (Test-Path -LiteralPath $faroData) {
    foreach ($f in @(Get-ChildItem -LiteralPath $faroData -File -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -ge $start.AddSeconds(-2) } | Sort-Object LastWriteTime)) {
        $logItems += [pscustomobject]@{ path = $f.FullName; length = $f.Length; last_write_time = $f.LastWriteTime.ToUniversalTime().ToString('o'); tail = @() }
    }
}
Write-ProgressLog "logs=$($logItems.Count); cleaning up"

$forced = @()
foreach ($procId in $trackedProcs) {
    try {
        $q = Get-Process -Id $procId -ErrorAction SilentlyContinue
        if ($null -ne $q) {
            Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue
            $forced += $procId
        }
    } catch { }
}
Start-Sleep -Milliseconds 800
$remaining = @()
foreach ($q in @(Get-Process -ErrorAction SilentlyContinue)) {
    if ($q.ProcessName -match '^(SCENE|libcef)') {
        $remaining += [pscustomobject]@{ id = $q.Id; name = $q.ProcessName }
    }
}
Write-ProgressLog "cleanup forced=$($forced -join ',') remaining=$($remaining.Count)"

function JsonString($v) {
    if ($null -eq $v) { return 'null' }
    $s = [string]$v
    $sb = New-Object System.Text.StringBuilder
    [void]$sb.Append('"')
    foreach ($ch in $s.ToCharArray()) {
        $code = [int]$ch
        if ($ch -eq '\') { [void]$sb.Append('\\') }
        elseif ($ch -eq '"') { [void]$sb.Append('\"') }
        elseif ($code -eq 13) { [void]$sb.Append('\r') }
        elseif ($code -eq 10) { [void]$sb.Append('\n') }
        elseif ($code -eq 9) { [void]$sb.Append('\t') }
        elseif ($code -lt 32) { [void]$sb.Append(('\u{0:x4}' -f $code)) }
        else { [void]$sb.Append($ch) }
    }
    [void]$sb.Append('"')
    return $sb.ToString()
}
function JsonBool($v) { if ($null -eq $v) { return 'null' }; if ($v) { return 'true' }; return 'false' }
function JsonNum($v) { if ($null -eq $v) { return 'null' }; return [string]$v }

Write-ProgressLog "building report"
$procJson = @($procRows | ForEach-Object {
    '{"id":' + (JsonNum $_.id) + ',"name":' + (JsonString $_.name) + ',"path":' + (JsonString $_.path) + ',"main_window_handle":' + (JsonNum $_.main_window_handle) + ',"main_window_title":' + (JsonString $_.main_window_title) + ',"responding":' + (JsonBool $_.responding) + ',"start_time":' + (JsonString $_.start_time) + '}'
}) -join ','
$shotJson = @($shots | ForEach-Object {
    $o = '{"kind":' + (JsonString $_.kind) + ',"path":' + (JsonString $_.path) + ',"bytes":' + (JsonNum $_.bytes)
    if (($_.PSObject.Properties.Name -contains 'rect') -and ($null -ne $_.rect)) {
        $r = $_.rect
        $o += ',"rect":{"left":' + (JsonNum $r.left) + ',"top":' + (JsonNum $r.top) + ',"right":' + (JsonNum $r.right) + ',"bottom":' + (JsonNum $r.bottom) + '}'
    }
    if ($_.PSObject.Properties.Name -contains 'message') { $o += ',"message":' + (JsonString $_.message) }
    $o + '}'
}) -join ','
$logJson = @($logItems | ForEach-Object {
    $tailJson = @($_.tail | ForEach-Object { JsonString $_ }) -join ','
    '{"path":' + (JsonString $_.path) + ',"length":' + (JsonNum $_.length) + ',"last_write_time":' + (JsonString $_.last_write_time) + ',"tail":[' + $tailJson + ']}'
}) -join ','
$forcedJson = @($forced | ForEach-Object { JsonNum $_ }) -join ','
$remJson = @($remaining | ForEach-Object { '{"id":' + (JsonNum $_.id) + ',"name":' + (JsonString $_.name) + '}' }) -join ','

$jsonPath = Join-Path $outFull 'launch-report.json'
$lines = @(
    '{',
    '  "schema": "scenelasp.verify-scene-launch.v1",',
    '  "exe_path": ' + (JsonString $exeFull) + ',',
    '  "exe_sha256": ' + (JsonString $sha) + ',',
    '  "started_utc": ' + (JsonString $startUtc) + ',',
    '  "observed_utc": ' + (JsonString $observedAt) + ',',
    '  "wait_seconds": ' + (JsonNum $WaitSeconds) + ',',
    '  "launched_pid": ' + (JsonNum $launchedPid) + ',',
    '  "exited_during_wait": ' + (JsonBool $exited) + ',',
    '  "main_window_handle": ' + (JsonNum $mainHandle.ToInt64()) + ',',
    '  "main_window_title": ' + (JsonString $mainTitle) + ',',
    '  "processes_observed": [' + $procJson + '],',
    '  "screenshots": [' + $shotJson + '],',
    '  "recent_log_files": [' + $logJson + '],',
    '  "cleanup": {"forced_stop_pids": [' + $forcedJson + '], "remaining_matching_processes": [' + $remJson + ']},',
    '  "note": ' + (JsonString 'UIA omitted because the CEF accessibility provider can hang headless capture; process/window titles and screenshots are captured.'),
    '}'
)
$json = ($lines -join "`n") + "`n"
[System.IO.File]::WriteAllText($jsonPath, $json, (New-Object System.Text.UTF8Encoding($false)))
Write-ProgressLog "done report=$jsonPath"
Write-Output $jsonPath
