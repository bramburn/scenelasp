param(
    [string]$ExePath = 'C:\Program Files\FARO\SCENE\2027.0.1.17980\SCENE.exe',
    [string]$OutputDir = 'C:\dev\scenelasp\evidence\runtime\license-patch-2027',
    [int]$WaitSeconds = 25
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes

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

$existing = @(Get-Process -Name 'SCENE' -ErrorAction SilentlyContinue)
if ($existing.Count -gt 0) { throw "SCENE.exe is already running (PID(s): $($existing.Id -join ', ')); refusing to launch a second copy." }

$sha = (Get-FileHash -LiteralPath $exeFull -Algorithm SHA256).Hash.ToLowerInvariant()
$start = Get-Date
$startUtc = $start.ToUniversalTime().ToString('o')
$logDir = Join-Path $env:TEMP 'SCENELogs'
$beforeLogNames = @()
if (Test-Path -LiteralPath $logDir) { $beforeLogNames = @(Get-ChildItem -LiteralPath $logDir -File -ErrorAction SilentlyContinue | ForEach-Object { $_.Name }) }

$proc = Start-Process -FilePath $exeFull -WorkingDirectory ([System.IO.Path]::GetDirectoryName($exeFull)) -PassThru
$launchedPid = $proc.Id
$mainHandle = [IntPtr]::Zero
$mainTitle = ''
$exited = $false
$exitCode = $null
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

# Snapshot all processes whose image path is under the install directory or named SCENE/libcef.
$installDir = [System.IO.Path]::GetDirectoryName($exeFull)
$procRows = @()
$trackedProcs = @()
$allProcs = @(Get-Process -ErrorAction SilentlyContinue)
foreach ($q in $allProcs) {
    $path = $null
    try { $path = $q.Path } catch { }
    if ($q.ProcessName -match '^(SCENE|libcef|FARO\.SCENE\.LicensingTool)' -or ($path -and $path.StartsWith($installDir, [System.StringComparison]::OrdinalIgnoreCase))) {
        $row = [ordered]@{
            id = $q.Id
            name = $q.ProcessName
            path = $path
            main_window_handle = $q.MainWindowHandle.ToInt64()
            main_window_title = [string]$q.MainWindowTitle
            responding = $null
            start_time = $null
        }
        try { $row.responding = $q.Responding } catch { }
        try { $row.start_time = $q.StartTime.ToUniversalTime().ToString('o') } catch { }
        $procRows += [pscustomobject]$row
        $trackedProcs += $q.Id
    }
}

# Bring the app main window forward before capturing, then screenshot primary screen and main window rectangle.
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

# Bounded UIA inventory for top-level windows belonging to SCENE/CEF/licensing processes.
$uiaRows = @()
try {
    $root = [System.Windows.Automation.AutomationElement]::RootElement
    $children = $root.FindAll([System.Windows.Automation.TreeScope]::Children, [System.Windows.Automation.Condition]::TrueCondition)
    foreach ($child in $children) {
        try {
            $cid = [int]$child.Current.ProcessId
            if ($trackedProcs -contains $cid) {
                $uiaRows += [pscustomobject]@{
                    process_id = $cid
                    name = [string]$child.Current.Name
                    control_type = [string]$child.Current.ControlType.ProgrammaticName
                    class_name = [string]$child.Current.ClassName
                    automation_id = [string]$child.Current.AutomationId
                    enabled = [bool]$child.Current.IsEnabled
                    offscreen = [bool]$child.Current.IsOffscreen
                    window_handle = $child.Current.NativeWindowHandle
                }
            }
        } catch { }
    }
} catch {
    $uiaRows += [pscustomobject]@{ error = $_.Exception.Message }
}

# Log capture: new SCENELogs files and any files recently written under LocalAppData/FARO/SCENE.
$logItems = @()
foreach ($dir in @($logDir, (Join-Path $env:LOCALAPPDATA 'FARO\SCENE'), (Join-Path $env:LOCALAPPDATA 'Temp\SCENECrashHandler'))) {
    if (Test-Path -LiteralPath $dir) {
        $files = @(Get-ChildItem -LiteralPath $dir -File -Recurse -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -ge $start.AddSeconds(-2) } | Sort-Object LastWriteTime)
        foreach ($f in $files) {
            $tail = @()
            try { $tail = @(Get-Content -LiteralPath $f.FullName -Tail 80 -ErrorAction Stop) } catch { $tail = @("read_error: $($_.Exception.Message)") }
            $logItems += [pscustomobject]@{
                path = $f.FullName
                length = $f.Length
                last_write_time = $f.LastWriteTime.ToUniversalTime().ToString('o')
                tail = $tail
            }
        }
    }
}

# Bounded cleanup of the process tree we launched (only PIDs recorded above).
$closeRequested = @()
foreach ($procId in $trackedProcs) {
    $q = Get-Process -Id $procId -ErrorAction SilentlyContinue
    if ($null -ne $q -and $q.MainWindowHandle -ne [IntPtr]::Zero) {
        try { [void]$q.CloseMainWindow(); $closeRequested += $procId } catch { }
    }
}
Start-Sleep -Seconds 4
$forced = @()
foreach ($procId in $trackedProcs) {
    $q = Get-Process -Id $procId -ErrorAction SilentlyContinue
    if ($null -ne $q) {
        try { Stop-Process -Id $procId -Force -ErrorAction SilentlyContinue; $forced += $procId } catch { }
    }
}
Start-Sleep -Seconds 1
$remaining = @()
foreach ($q in @(Get-Process -ErrorAction SilentlyContinue)) {
    $path = $null
    try { $path = $q.Path } catch { }
    if ($q.ProcessName -match '^(SCENE|libcef)' -or ($path -and $path.StartsWith($installDir, [System.StringComparison]::OrdinalIgnoreCase))) {
        $st = $null
        try { $st = $q.StartTime.ToUniversalTime().ToString('o') } catch { }
        $remaining += [pscustomobject]@{ id = $q.Id; name = $q.ProcessName; path = $path; start_time = $st }
    }
}

$report = [ordered]@{
    schema = 'scenelasp.verify-scene-launch.v1'
    exe_path = $exeFull
    exe_sha256 = $sha
    started_utc = $startUtc
    observed_utc = $observedAt
    wait_seconds = $WaitSeconds
    launched_pid = $launchedPid
    exited_during_wait = $exited
    main_window_handle = $mainHandle.ToInt64()
    main_window_title = $mainTitle
    processes_observed = $procRows
    uia_top_level_windows = $uiaRows
    screenshots = $shots
    recent_log_files = $logItems
    cleanup = [ordered]@{
        close_main_window_requested = $closeRequested
        forced_stop_pids = $forced
        remaining_matching_processes = $remaining
    }
}
$jsonPath = Join-Path $outFull 'launch-report.json'
$json = $report | ConvertTo-Json -Depth 12
[System.IO.File]::WriteAllText($jsonPath, $json, (New-Object System.Text.UTF8Encoding($false)))
Write-Output $jsonPath
