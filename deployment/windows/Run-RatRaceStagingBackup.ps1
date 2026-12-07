param([ValidateSet('Capture', 'OnlineCapture', 'Check')][string]$Mode = 'Check')
$ErrorActionPreference = 'Stop'
if ($Mode -eq 'OnlineCapture') {
    & (Join-Path $PSScriptRoot 'Run-RatRaceOnlineBackup.ps1') -Environment Staging
    return
}
# Deliberately fixed staging scope. No live paths or retention apply option.
$root = 'G:\RatRace_Staging'
$python = Join-Path $root 'venv\Scripts\python.exe'
$stateRoot = Join-Path $root 'backup-operations'
$statusPath = Join-Path $stateRoot 'capture-status.json'
$checkPath = Join-Path $stateRoot 'check-status.json'
$tool = Join-Path $PSScriptRoot '..\..\scripts\staging_backup.py'
. (Join-Path $PSScriptRoot 'RatRaceProcessHelpers.ps1')
. (Join-Path $PSScriptRoot 'RatRaceBackupCheckContention.ps1')
$names = @('RatRaceStagingWeb', 'RatRaceStagingWorker')
$eventSource = 'RatRaceStagingBackup'
$mutex = New-Object Threading.Mutex($false, 'Global\RatRaceStagingBackup')
$locked = $false
$paused = @()
$failed = $false
$stage = 'initialization'
$failureStage = ''
$failureLine = 0
function Save-State($path, $state, $detail) {
    $record = @{state=$state; checked_at=[DateTime]::UtcNow.ToString('o'); detail=$detail;
        stage=$stage; failure_stage=$failureStage; failure_line=$failureLine}
    $record | ConvertTo-Json | Set-Content -LiteralPath "$path.tmp" -Encoding UTF8
    Move-Item -LiteralPath "$path.tmp" -Destination $path -Force
}
function Run-Check($command) {
    $script:stage = "python-$command"
    $environmentArgument = if ($webEnvironment) { @('--environment', $webEnvironment) }
    & $python $tool $command --root $root @environmentArgument
    if ($LASTEXITCODE -ne 0) { throw "Staging backup $command failed; inspect protected artifacts." }
}
function Confirm-SelectedReadiness([object]$task) {
    $port = Get-RatRaceWebTaskPort $task
    $releaseId = Split-Path -Leaf (Get-RatRaceTaskPathArgument $task ReleaseRoot $root)
    $ports = @($port,$layout.Port)
    foreach ($listener in $ports) {
        $health = Invoke-RestMethod "http://127.0.0.1:$listener/health/ready/" -Headers @{Host='dev.tgsrr.com';'X-Forwarded-Proto'='https'} -TimeoutSec 4
        if ($health.release -ne $releaseId -or -not $health.checks.reference_worker) {
            throw 'Selected staging web or proxy did not report expected readiness.'
        }
    }
}
try {
    try { $locked = $mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] {
        $locked = $true
        $stage = 'abandoned staging backup mutex'
        throw
    }
    if (!$locked -and $Mode -eq 'Check' -and
        (Test-RatRaceBackupCheckContention 'RatRaceStagingBackup' $stateRoot (Join-Path $root 'backups'))) {
        Write-EventLog -LogName Application -Source $eventSource -EntryType Information -EventId 4102 -Message 'Check skipped: staging mutex busy during a recent capture. No verification ran.'
        return
    }
    if (-not $locked) { throw 'Another backup operation is active.' }
    if (-not (Test-Path -LiteralPath $stateRoot -PathType Container)) { throw 'Protected state directory missing.' }
    $layout = Get-RatRaceStagingIngressLayout $root
    $webTask = Get-RatRaceStagingWebTask $layout
    $names = @($webTask.TaskName, 'RatRaceStagingWorker')
    if ($Mode -eq 'Check') {
        $verifiedPackage = Run-Check 'check' | Select-Object -Last 1
        $status = Get-Content -LiteralPath $statusPath -Raw | ConvertFrom-Json
        if ($status.state -ne 'success' -or [DateTime]::Parse($status.checked_at).ToUniversalTime() -lt [DateTime]::UtcNow.AddHours(-30)) {
            throw 'Latest backup run failed, was interrupted, or is stale.'
        }
        foreach ($name in @($names) + @('RatRaceStagingBackup')) {
            if (-not (Get-ScheduledTask -TaskName $name).Settings.Enabled) { throw 'A staging task is disabled.' }
        }
        if ((Get-ScheduledTaskInfo -TaskName 'RatRaceStagingBackup').LastTaskResult -ne 0) {
            throw 'Task Scheduler reports an unsuccessful backup run.'
        }
        Assert-RatRaceWorkerCompatibility $webTask (Get-ScheduledTask -TaskName 'RatRaceStagingWorker') $root
        Confirm-SelectedReadiness $webTask
        Save-State $checkPath 'success' @{package=(Split-Path -Leaf $verifiedPackage);message='Backup integrity, freshness and selected web readiness verified.'}
    } else {
        Save-State $statusPath 'running' 'Capture starting.'
        $workerTask = Get-ScheduledTask -TaskName 'RatRaceStagingWorker'
        $webEnvironment = Get-RatRaceTaskPathArgument $webTask EnvironmentFile $root
        Run-Check 'preflight'
        if ((Get-Volume -DriveLetter G).SizeRemaining -lt 2GB) { throw 'Insufficient backup disk space.' }
        $releaseLine = @(Get-Content -LiteralPath $webEnvironment | Where-Object { $_ -match '^RELEASE_ID=' })
        $stage = 'validate-task-release'
        $webPort = Get-RatRaceWebTaskPort $webTask
        if ($releaseLine.Count -ne 1) { throw 'Release identity missing or ambiguous.' }
        $release = ($releaseLine[0] -split '=', 2)[1].Trim().Trim('"').Trim("'")
        if ($release -notmatch '^[a-f0-9]{7,40}$') { throw 'Invalid release identity.' }
        $releasePath = Join-Path $root "releases\$release"
        if ((Get-RatRaceTaskPathArgument $webTask ReleaseRoot $root) -ne $releasePath) {
            throw 'Staging web task is not running the expected release.'
        }
        foreach ($task in @($webTask, $workerTask)) {
            if (-not $task.Settings.Enabled -or $task.State -ne 'Running' -or
                (Get-RatRaceTaskPathArgument $task PythonExecutable $root) -ne $python) {
                throw 'Staging task is not running under the expected runtime.'
            }
        }
        Assert-RatRaceWorkerCompatibility $webTask $workerTask $root
        $stage = 'exclusive-staging-web-preflight'
        $processes = @(Get-CimInstance Win32_Process)
        $webRoots = @(Get-RatRaceDeploymentProcessRoots -Processes $processes -InstallationRoot $root -PythonExecutable $python -Process Web)
        if ($webRoots.Count -ne 1) {
            throw 'Capture requires exactly one staging web process tree before either task is stopped.'
        }
        # Operator deployments must not overlap this window. Disable triggers before stopping.
        $stage = 'disable-staging-triggers'
        foreach ($name in $names) {
            $paused += $name
            Disable-ScheduledTask -TaskName $name | Out-Null
        }
        $stage = 'cooperative-staging-stop'
        & (Join-Path $PSScriptRoot 'Stop-RatRaceStagingProcesses.ps1') -WebTaskName $webTask.TaskName
        $stage = 'verify-staging-stopped'
        Assert-RatRaceDeploymentStopped -Processes @(Get-CimInstance Win32_Process) -InstallationRoot $root -PythonExecutable $python
        if (Get-NetTCPConnection -LocalPort $webPort -State Listen -ErrorAction SilentlyContinue) { throw 'Staging web listener remains.' }
        Run-Check 'capture'
        Run-Check 'check'
    }
} catch {
    $failed = $true
    $failureStage = $stage
    $failureLine = $_.InvocationInfo.ScriptLineNumber
    # Avoid writing exception/child details that might contain protected information.
    if ($locked -and (Test-Path -LiteralPath $stateRoot)) {
        if ($Mode -eq 'Capture') { Save-State $statusPath 'failed' 'Capture or verification failed; review retained artifacts and task history.' }
        else { Save-State $checkPath 'failed' 'Backup failed, stale, missing, corrupt, or staging task disabled.' }
    }
} finally {
    foreach ($name in $paused) {
        try {
            Enable-ScheduledTask -TaskName $name | Out-Null
            Start-ScheduledTask -TaskName $name
        } catch { $failed = $true; $failureStage = 'restart-staging-task'; $failureLine=$_.InvocationInfo.ScriptLineNumber }
    }
    if ($paused.Count) {
        $ready = $false
        for ($attempt=0; $attempt -lt 45; $attempt++) {
            Start-Sleep -Seconds 2
            try {
                Confirm-SelectedReadiness $webTask
                $processes = @(Get-CimInstance Win32_Process)
                $web = @(Get-RatRaceDeploymentProcessRoots -Processes $processes -InstallationRoot $root -PythonExecutable $python -Process Web)
                $worker = @(Get-RatRaceDeploymentProcessRoots -Processes $processes -InstallationRoot $root -PythonExecutable $python -Process Worker)
                if ($web.Count -eq 1 -and $worker.Count -eq 1) { $ready=$true; break }
            } catch { }
        }
        if (-not $ready) { $failed=$true; $failureStage='staging-readiness' }
    }
    if ($locked -and $Mode -eq 'Capture' -and (Test-Path -LiteralPath $stateRoot)) {
        if ($failed) { Save-State $statusPath 'failed' 'Backup or staging recovery failed; operator review required.' }
        else { Save-State $statusPath 'success' 'Backup verified; staging web and worker readiness restored.' }
    }
    if ($locked) { $mutex.ReleaseMutex() }
    $mutex.Dispose()
}
if ($failed) {
    Write-EventLog -LogName Application -Source $eventSource -EntryType Error -EventId 4101 -Message "Staging backup $Mode failed. Review $stateRoot and Task Scheduler."
    exit 1
}
Write-EventLog -LogName Application -Source $eventSource -EntryType Information -EventId 4100 -Message "Staging backup $Mode passed. Status: $stateRoot"
exit 0
