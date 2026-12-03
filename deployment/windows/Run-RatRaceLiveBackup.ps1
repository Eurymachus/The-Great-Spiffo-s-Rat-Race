param([Parameter(Mandatory=$true)][ValidateSet('Capture','Check','Preview')][string]$Mode)
$ErrorActionPreference = 'Stop'
$root = 'G:\RatRace'
$state = Join-Path $root 'backup-operations'
if (!$PSScriptRoot.StartsWith($state + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Use the protected live bundle.' }
. (Join-Path $PSScriptRoot 'RatRaceProcessHelpers.ps1')
$backupRoot = Join-Path $state 'packages'
$names = @('RatRaceWeb','RatRaceWorker')
$mutex = New-Object Threading.Mutex($false, 'Global\RatRaceLiveMaintenance')
$locked = $false
$paused = @()
$failure = ''
$detail = $null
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
    $ids = @(Get-RatRaceProcessTreeIds -Processes $snapshot -RootProcessIds $roots.ProcessId)
    $stageIds = @(Get-RatRaceProcessTreeIds -Processes $snapshot -RootProcessIds $stage.ProcessId)
    if ($roots.Count -ne 2 -or @($ids | Where-Object {$stageIds -contains $_}).Count) { throw 'Live writers are ambiguous.' }
    $requests = @(foreach ($role in 'web','worker') {
        $taskName = if ($role -eq 'web') { $webTask.TaskName } else { 'RatRaceWorker' }
        $roleLogs = $targets[$taskName].Logs
        $record = Get-Content -LiteralPath "$roleLogs\process-control\$role.json" -Raw | ConvertFrom-Json
        $process = $snapshot | Where-Object ProcessId -eq $record.pid
        if ($record.state -ne 'running' -or $record.token -notmatch '^[0-9a-f]{32}$' -or
            $ids -notcontains $record.pid -or $process.CommandLine -notmatch "run_logged_process\.py.*--label\s+$role(?:\s|$)") { throw 'Unexpected live logger.' }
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
    foreach ($id in $ids) {
        $old = $snapshot | Where-Object ProcessId -eq $id
        $current = Get-CimInstance Win32_Process -Filter "ProcessId=$id"
        if ($current -and $old.CreationDate -eq $current.CreationDate) {
            try { Stop-Process -Id $id -Force -ErrorAction Stop }
            catch {
                $current = Get-CimInstance Win32_Process -Filter "ProcessId=$id"
                if ($current -and $old.CreationDate -eq $current.CreationDate) { throw }
            }
        }
    }
    Assert-RatRaceDeploymentStopped -Processes @(Get-CimInstance Win32_Process) -InstallationRoot $root -PythonExecutable $python
}
try {
    try { $locked = $mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $locked = $true }
    if (!$locked) { throw 'Maintenance already active.' }
    $webTask = Get-RatRaceActiveWebTask 'RatRaceWeb' $root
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
    if ($Mode -eq 'Capture') {
        $phase = 'preflight'
        if ((Get-Volume -DriveLetter G).SizeRemaining -lt 12GB) { throw 'Insufficient free space.' }
        foreach ($name in $names) {
            Disable-ScheduledTask -TaskName $name | Out-Null
            $paused += $name
        }
        $phase = 'stop live writers'
        Stop-LiveWriters
    }
    $phase = $Mode
    $output = & $python (Join-Path $PSScriptRoot '..\..\scripts\live_backup.py') $Mode.ToLowerInvariant() --environment $target.Environment --backups $backupRoot --logs "$logDir\routine"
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
        if ($paused.Count) {
            $ready = $false
            for ($i=0; $i -lt 35; $i++) {
                try {
                    $health = Invoke-RestMethod "http://127.0.0.1:$webPort/health/ready/" -Headers @{Host='tgsrr.com';'X-Forwarded-Proto'='https'} -TimeoutSec 4
                    if ($health.release -eq $release -and $health.checks.reference_worker) { $ready=$true;break }
                } catch {}
                Start-Sleep -Seconds 2
            }
            if (!$ready) { $failure += ' live readiness recovery failed' }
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
