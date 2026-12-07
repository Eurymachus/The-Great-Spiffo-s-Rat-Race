param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{8}$')][string]$Release,
    [Parameter(Mandatory=$true)][string]$Archive,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{64}$')][string]$ArchiveHash
)
$ErrorActionPreference = 'Stop'
$root = 'G:\RatRace_Staging'
$candidate = Join-Path $root "releases\$Release"
$python = Join-Path $root 'venv\Scripts\python.exe'
. (Join-Path $PSScriptRoot 'RatRaceProcessHelpers.ps1')
$mutex = New-Object Threading.Mutex($false, 'Global\RatRaceStagingBackup')
$locked = $false
$startedChange = $false
$changed = @()
$paused = @()
$saved = @{}

function Wait-Pair([string]$Id) {
    $deadline = [DateTime]::UtcNow.AddSeconds(90)
    do {
        try {
            $ready = Invoke-RestMethod "http://127.0.0.1:$($layout.Port)/health/ready/" -Headers @{
                Host='dev.tgsrr.com'; 'X-Forwarded-Proto'='https'
            } -TimeoutSec 4
            if ($ready.status -eq 'ready' -and $ready.release -eq $Id -and $ready.checks.reference_worker) {
                return $ready
            }
        } catch { }
        Start-Sleep -Milliseconds 500
    } while ([DateTime]::UtcNow -lt $deadline)
    throw 'Staging pair did not become ready through its selected proxy.'
}

try {
    $locked = $mutex.WaitOne(0)
    if (!$locked) { throw 'Staging deployment or backup already active.' }
    $layout = Get-RatRaceStagingIngressLayout $root
    $web = Get-RatRaceLayoutWebTask $layout
    $worker = Get-ScheduledTask -TaskName RatRaceStagingWorker
    $tasks = @($web, $worker)
    Assert-RatRaceWorkerCompatibility $web $worker $root
    foreach ($task in $tasks) {
        if ($task.State -ne 'Running' -or !$task.Settings.Enabled -or
            (Get-RatRaceTaskPathArgument $task PythonExecutable $root) -ne $python) {
            throw 'Expected an enabled running staging pair on the canonical runtime.'
        }
        $saved[$task.TaskName] = Export-ScheduledTask -TaskName $task.TaskName
    }
    $oldRelease = Split-Path -Leaf (Get-RatRaceTaskPathArgument $web ReleaseRoot $root)
    $oldEnv = Get-RatRaceTaskPathArgument $web EnvironmentFile $root
    $baseline = Wait-Pair $oldRelease
    $tool = Join-Path $PSScriptRoot '..\..\scripts\staging_backup.py'
    & $python $tool check --root $root
    if ($LASTEXITCODE) { throw 'The staging rollback checkpoint did not verify.' }
    & $python $tool preflight --root $root --environment $oldEnv
    if ($LASTEXITCODE) { throw 'The staging background queue is not safe to stop.' }
    if ((Get-FileHash -LiteralPath $Archive -Algorithm SHA256).Hash -ne $ArchiveHash -or
        (Test-Path -LiteralPath $candidate)) { throw 'Candidate archive integrity or destination check failed.' }
    Expand-Archive -LiteralPath $Archive -DestinationPath $candidate
    $state = Join-Path $root "backup-operations\paired-deploy-$Release"
    New-Item -ItemType Directory -Path $state | Out-Null
    & (Join-Path $PSScriptRoot 'Protect-RatRaceArtifact.ps1') -Path $state
    foreach ($task in $tasks) {
        [IO.File]::WriteAllText((Join-Path $state ($task.TaskName + '.xml')), $saved[$task.TaskName])
    }
    $envFile = Join-Path $state 'staging.env'
    Copy-Item -LiteralPath $oldEnv -Destination $envFile
    $setter = Join-Path $PSScriptRoot 'Set-RatRaceEnvironmentValue.ps1'
    & $setter -EnvironmentFile $envFile -Name RELEASE_ID -Value $Release
    & $setter -EnvironmentFile $envFile -Name RATRACE_COMPATIBLE_WORKER_RELEASE -Value $Release
    & $setter -EnvironmentFile $envFile -Name FILE_CHECKPOINT_COORDINATION -Value '1'
    & $setter -EnvironmentFile $envFile -Name STATIC_ROOT -Value (Join-Path $candidate 'collected-static')
    & (Join-Path $PSScriptRoot 'Import-RatRaceEnvironment.ps1') -EnvironmentFile $envFile
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $manage = Join-Path $candidate 'apps\website\manage.py'
    $plan = & $python $manage migrate --plan
    if ($LASTEXITCODE -or !($plan -match '^\s*No planned migration operations\.$')) {
        throw 'The paired handoff requires an empty migration plan.'
    }
    & $python $manage collectstatic --noinput --verbosity 0
    if ($LASTEXITCODE) { throw 'Static collection failed.' }
    $runner = Join-Path $candidate 'deployment\windows\Start-RatRaceScheduledProcess.ps1'
    $actions = @{}
    foreach ($task in $tasks) {
        $oldRoot = Get-RatRaceTaskPathArgument $task ReleaseRoot $root
        $priorEnv = Get-RatRaceTaskPathArgument $task EnvironmentFile $root
        $argsText = $task.Actions[0].Arguments
        $argsText = $argsText.Replace('"' + (Join-Path $oldRoot 'deployment\windows\Start-RatRaceScheduledProcess.ps1') + '"','"' + $runner + '"')
        $argsText = $argsText.Replace('"' + $oldRoot + '"','"' + $candidate + '"')
        $argsText = $argsText.Replace('"' + $priorEnv + '"','"' + $envFile + '"')
        if (!$argsText.Contains($runner) -or !$argsText.Contains($envFile)) { throw 'Task action did not match the expected runner.' }
        $actions[$task.TaskName] = New-ScheduledTaskAction -Execute $task.Actions[0].Execute -Argument $argsText
    }
    $startedChange = $true
    foreach ($task in $tasks) {
        $paused += $task.TaskName
        Disable-ScheduledTask -TaskName $task.TaskName | Out-Null
    }
    & (Join-Path $PSScriptRoot 'Stop-RatRaceStagingProcesses.ps1') -WebTaskName $web.TaskName
    foreach ($task in $tasks) {
        $changed += $task.TaskName
        Set-ScheduledTask -TaskName $task.TaskName -Action $actions[$task.TaskName] | Out-Null
    }
    foreach ($task in @($worker, $web)) {
        Enable-ScheduledTask -TaskName $task.TaskName | Out-Null
        Start-ScheduledTask -TaskName $task.TaskName
    }
    $ready = Wait-Pair $Release
    if (!$ready.file_checkpoint_coordination -or $ready.features.registration -ne $baseline.features.registration) {
        throw 'Coordinated readiness or release-control preservation failed.'
    }
    & (Join-Path $PSScriptRoot 'Get-RatRaceOnlineBackupInputs.ps1') -Environment Staging | Out-Null
    [pscustomobject]@{release=$Release;proxy=$layout.Port;web_task=$web.TaskName;worker=$worker.TaskName;registration=$ready.features.registration;rollback_root=$state} | ConvertTo-Json -Compress
} catch {
    $original = $_
    if ($startedChange) {
        foreach ($name in $changed) { Disable-ScheduledTask -TaskName $name | Out-Null }
        if ($changed.Count -eq 2 -and (Get-ScheduledTask -TaskName $web.TaskName).State -eq 'Running' -and
            (Get-ScheduledTask -TaskName $worker.TaskName).State -eq 'Running') {
            & (Join-Path $PSScriptRoot 'Stop-RatRaceStagingProcesses.ps1') -WebTaskName $web.TaskName
        } else {
            foreach ($name in $changed) {
                if ((Get-ScheduledTask -TaskName $name).State -eq 'Running') { Stop-ScheduledTask -TaskName $name }
            }
        }
        foreach ($name in $changed) { Register-ScheduledTask -TaskName $name -Xml $saved[$name] -Force | Out-Null }
        foreach ($name in $paused) {
            Enable-ScheduledTask -TaskName $name | Out-Null
            if ((Get-ScheduledTask -TaskName $name).State -ne 'Running') { Start-ScheduledTask -TaskName $name }
        }
        Wait-Pair $oldRelease | Out-Null
        Write-Output 'Original staging web and worker readiness restored.'
    }
    throw $original
} finally {
    if ($locked) { $mutex.ReleaseMutex() }
    $mutex.Dispose()
}
