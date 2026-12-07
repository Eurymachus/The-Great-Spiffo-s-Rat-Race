param([Parameter(Mandatory=$true)][ValidateSet('Capture','OnlineCapture','Check','Preview')][string]$Mode)
$ErrorActionPreference = 'Stop'
$root = 'G:\RatRace'
$state = Join-Path $root 'backup-operations'
if (!$PSScriptRoot.StartsWith($state + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Use the protected live bundle.' }
if ($Mode -eq 'OnlineCapture') {
    $receipt = @{mode=$Mode;state='failed';detail=$null;failure='Online capture did not complete.'}
    $receiptPath = Join-Path $state 'capture-status.json'
    try {
        $package = (& (Join-Path $PSScriptRoot 'Run-RatRaceOnlineBackup.ps1') -Environment Live | Select-Object -Last 1)
        if ($package -notmatch '^backup-\d{8}T\d{6}Z-[a-f0-9]+$') { throw 'Online capture did not return a verified package.' }
        $manifestPath = Join-Path $state "packages\$package\artifact.json"
        $manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
        if ($manifest.consistency -ne 'coordinated-postgresql-snapshot-and-files-v1') { throw 'Unexpected capture consistency.' }
        $receipt.release = $manifest.release
        $receipt.detail = @{
            package=$package;manifest_sha256=(Get-FileHash -LiteralPath $manifestPath -Algorithm SHA256).Hash.ToLowerInvariant()
            entries=@($manifest.files.PSObject.Properties).Count
        }
        $receipt.state = 'success'
        $receipt.failure = ''
    } catch {
        $receipt.failure = 'Online capture failed or was blocked. No maintenance fallback was attempted.'
    } finally {
        $receipt.checked_at = [datetime]::UtcNow.ToString('o')
        $temporary = "$receiptPath.$([guid]::NewGuid().ToString('N')).tmp"
        $receipt | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $temporary -Encoding UTF8
        Move-Item -LiteralPath $temporary -Destination $receiptPath -Force
    }
    if ($receipt.state -ne 'success') {
        Write-EventLog -LogName Application -Source RatRaceLiveMaintenance -EntryType Error -EventId 4101 -Message $receipt.failure
        exit 1
    }
    Write-EventLog -LogName Application -Source RatRaceLiveMaintenance -EntryType Information -EventId 4100 -Message "OnlineCapture passed. $package"
    $receipt.detail | ConvertTo-Json -Compress
    return
}
. (Join-Path $PSScriptRoot 'RatRaceProcessHelpers.ps1')
. (Join-Path $PSScriptRoot 'RatRaceBackupCheckContention.ps1')
$backupRoot = Join-Path $state 'packages'
$names = @('RatRaceWeb','RatRaceWorker')
$mutex = New-Object Threading.Mutex($false, 'Global\RatRaceLiveMaintenance')
$locked = $false
$paused = @()
$failure = ''
$detail = $null
$maintenance = $false
$webHeaders = @{Host='tgsrr.com';'X-Forwarded-Proto'='https'}
$phase = 'identify live tasks'
function Find-Argument($arguments,$name) {
    $match = [regex]::Match($arguments, '(?i)(?:^|\s)-' + $name + '\s+"(G:\\RatRace\\[^"]+)"')
    if (!$match.Success) { throw "Missing live $name." }
    $match.Groups[1].Value
}
function Stop-LiveWriters {
    $snapshot = @(Get-CimInstance Win32_Process)
    $roots = @(Get-RatRaceDeploymentProcessRoots -Processes $snapshot -InstallationRoot $root -PythonExecutable $python)
    $stageRoot = 'G:\RatRace_Staging'
    $stage = @(Get-RatRaceDeploymentProcessRoots -Processes $snapshot -InstallationRoot $stageRoot -PythonExecutable "$stageRoot\venv\Scripts\python.exe")
    if ($roots.Count -ne 2) { throw 'Live writers are ambiguous.' }
    $family = [Collections.Generic.List[object]]::new()
    foreach ($writer in $roots) {
        if ($writer.Name -ne 'powershell.exe' -or $writer.CommandLine -notmatch 'Start-RatRaceScheduledProcess\.ps1') {
            throw 'Unexpected live launcher.'
        }
        $family.Add($writer)
    }
    for ($index = 0; $index -lt $family.Count; $index++) {
        $parent = $family[$index]
        foreach ($child in $snapshot | Where-Object {$_.ParentProcessId -eq $parent.ProcessId -and $_.CreationDate -ge $parent.CreationDate}) {
            if ($child.Name -eq 'conhost.exe' -and $child.ExecutablePath -eq "$env:windir\System32\conhost.exe") { continue }
            if ($child.Name -ne 'python.exe' -or $child.CommandLine -notmatch [regex]::Escape($python) -or
                $stage.ProcessId -contains $child.ProcessId) { throw 'Unexpected live launcher child.' }
            $family.Add($child)
        }
    }
    $requests = @(foreach ($role in 'web','worker') {
        $taskName = if ($role -eq 'web') { $webTask.TaskName } else { 'RatRaceWorker' }
        $roleLogs = $targets[$taskName].Logs
        $record = Get-Content -LiteralPath "$roleLogs\process-control\$role.json" -Raw | ConvertFrom-Json
        $process = $family | Where-Object ProcessId -eq $record.pid
        if ($record.state -ne 'running' -or $record.token -notmatch '^[0-9a-f]{32}$' -or
            -not $process -or $process.CommandLine -notmatch "run_logged_process\.py.*--label\s+$role(?:\s|$)" -or
            $process.CommandLine -notmatch [regex]::Escape("$roleLogs\process-control") -or
            [Math]::Abs(($process.CreationDate.ToUniversalTime()-([DateTimeOffset]$record.started_at).UtcDateTime).TotalSeconds) -gt 30) { throw 'Unexpected live logger.' }
        $request = Join-Path "$roleLogs\process-control" ($record.token + '.stop')
        if (Test-Path -LiteralPath $request) { throw 'Live logger stop already requested.' }
        @{Path=$request;Token=$record.token}
    })
    foreach ($request in $requests) { [IO.File]::WriteAllText($request.Path, $request.Token) }
    $until = [datetime]::UtcNow.AddSeconds(15)
    do {
        $active = @(Get-RatRaceDeploymentProcessRoots -Processes @(Get-CimInstance Win32_Process) -InstallationRoot $root -PythonExecutable $python)
        if (!$active.Count) { return }
        Start-Sleep -Milliseconds 500
    } while ([datetime]::UtcNow -lt $until)
    foreach ($name in $names) { Stop-ScheduledTask -TaskName $name }
    for ($index=$family.Count-1; $index -ge 0; $index--) {
        $old = $family[$index]
        $current = Get-CimInstance Win32_Process -Filter "ProcessId=$($old.ProcessId)"
        if ($current -and $old.CreationDate -eq $current.CreationDate -and $old.CommandLine -eq $current.CommandLine) {
            try { Stop-Process -Id $old.ProcessId -Force -ErrorAction Stop }
            catch {
                $current = Get-CimInstance Win32_Process -Filter "ProcessId=$($old.ProcessId)"
                if ($current -and $old.CreationDate -eq $current.CreationDate) { throw }
            }
        }
    }
    Assert-RatRaceDeploymentStopped -Processes @(Get-CimInstance Win32_Process) -InstallationRoot $root -PythonExecutable $python
}
try {
    try { $locked = $mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] {
        $locked = $true
        if ($Mode -eq 'Check') { $phase = 'abandoned live maintenance mutex'; throw }
    }
    if (!$locked -and $Mode -eq 'Check' -and
        (Test-RatRaceBackupCheckContention 'RatRaceLiveBackup' $state $backupRoot)) {
        Write-EventLog -LogName Application -Source RatRaceLiveMaintenance -EntryType Information -EventId 4102 -Message 'Check skipped: maintenance mutex busy during a recent capture. No verification ran.'
        return
    }
    if (!$locked) { throw 'Maintenance already active.' }
    $ingress = Get-RatRaceLiveIngressProxy $root
    $selectionFile = $ingress.State
    $webTask = Get-RatRaceLayoutWebTask $ingress
    $names = @($webTask.TaskName, 'RatRaceWorker')
    $tasks = @(Get-ScheduledTask -TaskName $names)
    if ($tasks.Count -ne 2) { throw 'Expected two live tasks.' }
    $webPort = Get-RatRaceWebTaskPort $webTask
    $targets = @{}
    foreach ($task in $tasks) {
        if ($task.Actions.Count -ne 1 -or !$task.Settings.Enabled) { throw 'Live task disabled or ambiguous.' }
        $arguments = $task.Actions[0].Arguments
        $targets[$task.TaskName] = [pscustomobject]@{Release=(Find-Argument $arguments 'ReleaseRoot');Environment=(Find-Argument $arguments 'EnvironmentFile');
            Python=(Find-Argument $arguments 'PythonExecutable');Logs=(Split-Path (Find-Argument $arguments 'LogFile'))}
    }
    $target = $targets[$webTask.TaskName]
    if ($target.Python -ne $targets['RatRaceWorker'].Python) { throw 'Live task runtimes disagree.' }
    Assert-RatRaceWorkerCompatibility $webTask ($tasks | Where-Object TaskName -eq 'RatRaceWorker') $root
    $release = Split-Path $target.Release -Leaf
    if ($target.Release -ne "$root\releases\$release" -or $release -notmatch '^[a-f0-9]{7,40}$') { throw 'Unexpected live release.' }
    $python = $target.Python
    $logDir = $target.Logs
    $backupTool = Join-Path $PSScriptRoot '..\..\scripts\live_backup.py'
    if ($Mode -eq 'Capture') {
        $phase = 'preflight'
        if ((Get-Volume -DriveLetter G).SizeRemaining -lt 12GB) { throw 'Insufficient free space.' }
        & $python $backupTool preflight --environment $target.Environment --backups $backupRoot --logs "$logDir\routine"
        if ($LASTEXITCODE -ne 0) { throw 'Live backup preflight did not pass.' }
        $phase = 'exclusive live web and worker preflight'
        $roots = @(Get-RatRaceDeploymentProcessRoots -Processes @(Get-CimInstance Win32_Process) -InstallationRoot $root -PythonExecutable $python)
        if ($roots.Count -ne 2) { throw 'Capture requires one web and one worker before maintenance.' }
        $currentIngress = Get-RatRaceLiveIngressProxy $root
        if ($currentIngress.Port -ne $ingress.Port) { throw 'Live ingress changed during backup preflight.' }
        $node = $ingress.Node
        $proxyScript = $ingress.Script
        $proxyPort = $ingress.Port
        $readyUrl = "http://127.0.0.1:$proxyPort/health/ready/"
        if ((Get-Content -LiteralPath $selectionFile -Raw).Trim() -ne [string]$webPort) { throw 'Live proxy selection changed.' }
        $health = Invoke-RestMethod $readyUrl -Headers $webHeaders -TimeoutSec 4
        if ($health.release -ne $release -or -not $health.checks.reference_worker) { throw 'Live proxy did not report selected readiness.' }
        $phase = 'publish branded maintenance'
        & $node $proxyScript select $selectionFile $proxyPort $ingress.Slots[0] $ingress.Slots[1] maintenance
        if ($LASTEXITCODE -ne 0) { throw 'Could not select branded maintenance.' }
        $maintenance = $true
        $response = @(curl.exe --noproxy '*' -sS --max-time 5 -D - -o NUL -H 'Host: tgsrr.com' $readyUrl)
        if ($LASTEXITCODE -ne 0 -or -not ($response -match '^HTTP/1\.1 503') -or
            -not ($response -match '^X-RatRace-Maintenance:\s*1') -or -not ($response -match '^Retry-After:\s*60') -or
            -not ($response -match '^Cache-Control:\s*no-store')) { throw 'Branded maintenance response did not validate.' }
        foreach ($name in $names) {
            Disable-ScheduledTask -TaskName $name | Out-Null
            $paused += $name
        }
        $phase = 'stop live writers'
        Stop-LiveWriters
    }
    $phase = $Mode
    $output = & $python $backupTool $Mode.ToLowerInvariant() --environment $target.Environment --backups $backupRoot --logs "$logDir\routine"
    if ($LASTEXITCODE -ne 0) { throw (($output | Select-Object -Last 1) -replace '[^a-zA-Z :]', '') }
    $detail = $output | ConvertFrom-Json
} catch {
    $failure = "$phase - $($_.Exception.GetType().Name)"
    if ($_.Exception.Message -match '^Live maintenance failed: [A-Za-z]+$') { $failure += " $($_.Exception.Message)" }
} finally {
    try {
        foreach ($name in $paused) {
            Enable-ScheduledTask -TaskName $name | Out-Null
            Start-ScheduledTask -TaskName $name
        }
        if ($maintenance) {
            $ready = $false
            for ($i=0; $i -lt 35; $i++) {
                try {
                    $health = Invoke-RestMethod "http://127.0.0.1:$webPort/health/ready/" -Headers $webHeaders -TimeoutSec 4
                    if ($health.release -eq $release -and $health.checks.reference_worker) { $ready=$true;break }
                } catch {}
                Start-Sleep -Seconds 2
            }
            if (!$ready) { $failure += ' live readiness recovery failed' }
            else {
                & $node $proxyScript select $selectionFile $proxyPort $ingress.Slots[0] $ingress.Slots[1] $webPort tgsrr.com $release
                if ($LASTEXITCODE -ne 0) { throw 'Could not restore the live origin selection.' }
                $health = Invoke-RestMethod $readyUrl -Headers $webHeaders -TimeoutSec 4
                if ($health.release -ne $release -or -not $health.checks.reference_worker) { throw 'Live proxy recovery did not validate.' }
            }
        }
    } catch { $failure += ' live task restart failed' }
    if ($locked) {
        try {
            $status = if ($failure) {'failed'} else {'success'}
            $receipt = @{mode=$Mode;state=$status;checked_at=[datetime]::UtcNow.ToString('o');release=$release;detail=$detail;failure=$failure}
            $path = Join-Path $state ($Mode.ToLowerInvariant() + '-status.json')
            $receipt | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath "$path.tmp" -Encoding UTF8
            Move-Item -LiteralPath "$path.tmp" -Destination $path -Force
        } finally { $mutex.ReleaseMutex() }
    }
    $mutex.Dispose()
}
if ($failure) { Write-EventLog -LogName Application -Source RatRaceLiveMaintenance -EntryType Error -EventId 4101 -Message "$Mode failed. $failure"; exit 1 }
Write-EventLog -LogName Application -Source RatRaceLiveMaintenance -EntryType Information -EventId 4100 -Message "$Mode passed."
