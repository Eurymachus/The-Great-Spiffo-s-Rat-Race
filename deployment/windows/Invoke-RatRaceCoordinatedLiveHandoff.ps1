param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{8}$')][string]$Release,
    [Parameter(Mandatory=$true)][string]$Archive,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{64}$')][string]$ArchiveHash
)
$ErrorActionPreference = 'Stop'
& (Join-Path $PSScriptRoot 'Test-RatRaceDeploymentScript.ps1') -Path $PSCommandPath
$root = 'G:\RatRace'
$candidate = Join-Path $root "releases\$Release"
$headers = @{Host='tgsrr.com';'X-Forwarded-Proto'='https'}
. (Join-Path $PSScriptRoot 'RatRaceProcessHelpers.ps1')
$mutex = New-Object Threading.Mutex($false,'Global\RatRaceLiveMaintenance')
$locked = $false
$startedStandby = $false
$touchedWorker = $false
$selected = $false
$saved = @{}

function Read-Web([int]$Port) {
    $response = Invoke-WebRequest "http://127.0.0.1:$Port/health/ready/" -Headers $headers -SkipHttpErrorCheck -TimeoutSec 4
    $response.Content | ConvertFrom-Json
}

function Wait-Web([int]$Port, [string]$Id, [bool]$Full) {
    $end = [DateTime]::UtcNow.AddSeconds(90)
    do {
        try {
            $r = Read-Web $Port
            $checks = @($r.checks.PSObject.Properties | Where-Object {$_.Name -ne 'reference_worker'})
            if ($r.release -eq $Id -and $checks.Count -ge 5 -and
                !($checks | Where-Object {-not $_.Value}) -and (!$Full -or ($r.status -eq 'ready' -and $r.checks.reference_worker))) {
                return $r
            }
        } catch {}
        Start-Sleep -Milliseconds 400
    } while ([DateTime]::UtcNow -lt $end)
    throw "Slot $Port did not reach the expected readiness for $Id."
}

function Switch-Web([int]$Port,[string]$Id) {
    & $layout.Node $layout.Script select $layout.State $layout.Port $layout.Slots[0] $layout.Slots[1] $Port tgsrr.com $Id
    if ($LASTEXITCODE) { throw 'The live proxy refused the requested selection.' }
}

function Stop-VerifiedWriter($Task,[ValidateSet('web','worker')][string]$Role) {
    if ($Role -eq 'web' -and (Get-Content -LiteralPath $layout.State -Raw).Trim() -eq [string](Get-RatRaceWebTaskPort $Task)) {
        throw 'Refusing to stop the selected web process.'
    }
    $log = Get-RatRaceTaskPathArgument $Task LogFile $root
    $control = Join-Path (Split-Path -Parent $log) 'process-control'
    $descriptor = Join-Path $control "$Role.json"
    foreach ($path in $control,$descriptor) {
        if ((Get-Item -LiteralPath $path -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Redirected process control path.' }
    }
    $record = Get-Content -LiteralPath $descriptor -Raw | ConvertFrom-Json
    $p = Get-CimInstance Win32_Process -Filter "ProcessId=$($record.pid)"
    if ($record.state -ne 'running' -or $record.token -notmatch '^[a-f0-9]{32}$' -or !$p -or
        $p.CommandLine -notmatch [regex]::Escape($control) -or
        $p.CommandLine -notmatch "run_logged_process\.py.*--label\s+$Role(?:\s|$)" -or
        [Math]::Abs(($p.CreationDate.ToUniversalTime()-([DateTimeOffset]$record.started_at).UtcDateTime).TotalSeconds) -gt 30) {
        throw 'Writer logger identity could not be verified.'
    }
    $request = Join-Path $control ($record.token+'.stop')
    if (Test-Path -LiteralPath $request) { throw 'A stop request already exists.' }
    Disable-ScheduledTask -TaskName $Task.TaskName | Out-Null
    [IO.File]::WriteAllText($request,$record.token)
    $end = [DateTime]::UtcNow.AddSeconds(75)
    do {
        $current = Get-CimInstance Win32_Process -Filter "ProcessId=$($record.pid)"
        $result = Get-Content -LiteralPath $descriptor -Raw | ConvertFrom-Json
        if ((!$current -or $current.CreationDate -ne $p.CreationDate) -and $result.token -eq $record.token -and
            $result.state -eq 'exited' -and $result.exit_code -eq 0) { return }
        Start-Sleep -Milliseconds 400
    } while ([DateTime]::UtcNow -lt $end)
    throw 'The scoped writer did not seal cooperatively. No force termination was attempted.'
}

try {
    $locked = $mutex.WaitOne(0)
    if (!$locked) { throw 'Live deployment or backup is active.' }
    $layout = Get-RatRaceLiveIngressProxy $root
    $old = Get-RatRaceLayoutWebTask $layout
    $spare = Get-ScheduledTask -TaskName ($layout.WebTasks | Where-Object {$_ -ne $old.TaskName})
    $worker = Get-ScheduledTask -TaskName RatRaceWorker
    $python = Get-RatRaceTaskPathArgument $old PythonExecutable $root
    if ($python -ne (Get-RatRaceTaskPathArgument $worker PythonExecutable $root)) {
        throw 'The live web and worker use different Python runtimes.'
    }
    $oldPort = Get-RatRaceWebTaskPort $old
    $port = [int]($layout.Slots | Where-Object {$_ -ne $oldPort})
    if ($layout.Port -ne 8013 -or $oldPort -ne 8014 -or $port -ne 8000 -or
        $old.State -ne 'Running' -or $worker.State -ne 'Running' -or $spare.Settings.Enabled -or
        (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)) {
        throw 'Production layout or idle-slot state differs from the verified rollout.'
    }
    Assert-RatRaceWorkerCompatibility $old $worker $root
    $roots = @(Get-RatRaceDeploymentProcessRoots -Processes @(Get-CimInstance Win32_Process) -InstallationRoot $root -PythonExecutable $python)
    if ($roots.Count -ne 2) { throw 'Expected only the selected web and singleton worker.' }
    foreach ($task in $old,$spare,$worker) { $saved[$task.TaskName] = Export-ScheduledTask -TaskName $task.TaskName }
    $oldRoot = Get-RatRaceTaskPathArgument $old ReleaseRoot $root
    $oldId = Split-Path -Leaf $oldRoot
    $oldEnv = Get-RatRaceTaskPathArgument $old EnvironmentFile $root
    $logs = Split-Path -Parent (Get-RatRaceTaskPathArgument $old LogFile $root)
    $before = Wait-Web $layout.Port $oldId $true
    if (!$before.features.registration) { throw 'Production registration was expected open.' }
    $checkpointTool = Join-Path $PSScriptRoot '..\..\scripts\live_backup.py'
    & $python -B $checkpointTool check --environment $oldEnv --backups "$root\backup-operations\packages" --logs "$logs\routine"
    if ($LASTEXITCODE) { throw 'Live rollback checkpoint verification failed.' }
    & $python -B $checkpointTool preflight --environment $oldEnv --backups "$root\backup-operations\packages" --logs "$logs\routine"
    if ($LASTEXITCODE) { throw 'Live worker queue is not idle.' }
    if ((Get-FileHash -LiteralPath $Archive -Algorithm SHA256).Hash -ne $ArchiveHash) { throw 'Pinned archive integrity check failed.' }
    if (!(Test-Path -LiteralPath $candidate)) {
        Expand-Archive -LiteralPath $Archive -DestinationPath $candidate
    } else {
        $verify = @'
import hashlib, pathlib, sys, zipfile
archive, directory = sys.argv[1:]
base = pathlib.Path(directory)
with zipfile.ZipFile(archive) as z:
    expected = {i.filename for i in z.infolist() if not i.is_dir()}
    for name in expected:
        path = base / name
        if not path.is_file() or path.is_symlink() or hashlib.sha256(path.read_bytes()).digest() != hashlib.sha256(z.read(name)).digest():
            raise SystemExit("Previously prepared candidate differs from the pinned archive.")
    actual = {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()}
    extra = actual - expected - {"apps/website/.signup-email-correction-enabled"}
    if any(not path.startswith("collected-static/") for path in extra):
        raise SystemExit("Unexpected extra file in the prepared candidate.")
'@
        & $python -B -c $verify $Archive $candidate
        if ($LASTEXITCODE) { throw 'Existing candidate could not be verified.' }
    }
    $attempt = ([guid]::NewGuid().ToString('N')).Substring(0,8)
    $rollback = Join-Path $root "backup-operations\paired-deploy-$Release-$attempt"
    New-Item -ItemType Directory -Path $rollback | Out-Null
    & (Join-Path $PSScriptRoot 'Protect-RatRaceArtifact.ps1') -Path $rollback
    foreach ($name in $saved.Keys) { [IO.File]::WriteAllText((Join-Path $rollback "$name.xml"),$saved[$name]) }
    $envFile = Join-Path $rollback 'live.env'
    Copy-Item -LiteralPath $oldEnv -Destination $envFile
    $setter = Join-Path $PSScriptRoot 'Set-RatRaceEnvironmentValue.ps1'
    & $setter -EnvironmentFile $envFile -Name RELEASE_ID -Value $Release
    & $setter -EnvironmentFile $envFile -Name RATRACE_COMPATIBLE_WORKER_RELEASE -Value $Release
    & $setter -EnvironmentFile $envFile -Name FILE_CHECKPOINT_COORDINATION -Value '1'
    & $setter -EnvironmentFile $envFile -Name STATIC_ROOT -Value (Join-Path $candidate 'collected-static')
    if ((Test-Path -LiteralPath (Join-Path $oldRoot 'apps\website\.signup-email-correction-enabled')) -and
        !(Test-Path -LiteralPath (Join-Path $candidate 'apps\website\.signup-email-correction-enabled'))) {
        New-Item -ItemType File -Path (Join-Path $candidate 'apps\website\.signup-email-correction-enabled') | Out-Null
    }
    & (Join-Path $PSScriptRoot 'Import-RatRaceEnvironment.ps1') -EnvironmentFile $envFile
    $env:PYTHONDONTWRITEBYTECODE='1'
    $manage=Join-Path $candidate 'apps\website\manage.py'
    $plan=& $python $manage migrate --plan
    if ($LASTEXITCODE -or !($plan -match '^\s*No planned migration operations\.$')) { throw 'Live handoff requires an empty migration plan.' }
    & $python $manage collectstatic --noinput --verbosity 0
    if ($LASTEXITCODE) { throw 'Candidate static collection failed.' }
    & $python $manage check_production_deployment | Out-Null
    if ($LASTEXITCODE) { throw 'Candidate production configuration check failed.' }
    $runner = Join-Path $candidate 'deployment\windows\Start-RatRaceScheduledProcess.ps1'
    $runLogs = Join-Path $root "logs\paired-$Release"
    $webArgs = '-NoProfile -ExecutionPolicy Bypass -File "{0}" -Process Web -ReleaseRoot "{1}" -EnvironmentFile "{2}" -PythonExecutable "{3}" -LogFile "{4}" -Port {5} -DatabasePort 5432' -f $runner,$candidate,$envFile,$python,(Join-Path $runLogs 'web\web.log'),$port
    $workerArgs = '-NoProfile -ExecutionPolicy Bypass -File "{0}" -Process Worker -ReleaseRoot "{1}" -EnvironmentFile "{2}" -PythonExecutable "{3}" -LogFile "{4}" -DatabasePort 5432' -f $runner,$candidate,$envFile,$python,(Join-Path $runLogs 'worker\worker.log')
    $webAction=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument $webArgs
    $workerAction=New-ScheduledTaskAction -Execute 'powershell.exe' -Argument $workerArgs
    $startedStandby=$true
    Set-ScheduledTask -TaskName $spare.TaskName -Action $webAction | Out-Null
    Enable-ScheduledTask -TaskName $spare.TaskName | Out-Null
    Start-ScheduledTask -TaskName $spare.TaskName
    $candidateHealth=Wait-Web $port $Release $false
    if (!$candidateHealth.file_checkpoint_coordination -or
        (ConvertTo-Json $before.features -Compress) -cne (ConvertTo-Json $candidateHealth.features -Compress)) {
        throw 'Candidate coordination or release gates differ from the expected state.'
    }
    $signup=Invoke-WebRequest "http://127.0.0.1:$port/signup/" -Headers $headers -TimeoutSec 5
    if ($signup.StatusCode -ne 200 -or $signup.Content -notmatch 'age_gate_submission' -or
        ($signup.Headers['Content-Security-Policy'] -join ' ') -notmatch 'https://challenges\.cloudflare\.com') {
        throw 'Candidate signup form or Turnstile CSP failed.'
    }
    $transition=[DateTime]::UtcNow
    $touchedWorker=$true
    Stop-VerifiedWriter $worker worker
    Set-ScheduledTask -TaskName $worker.TaskName -Action $workerAction | Out-Null
    Enable-ScheduledTask -TaskName $worker.TaskName | Out-Null
    Start-ScheduledTask -TaskName $worker.TaskName
    Wait-Web $port $Release $true | Out-Null
    Switch-Web $port $Release
    $selected=$true
    $after=Wait-Web $layout.Port $Release $true
    if (!$after.file_checkpoint_coordination -or !$after.features.registration) { throw 'Selected slot failed coordinated signup readiness.' }
    [pscustomobject]@{release=$Release;port=$port;proxy=$layout.Port;worker_transition_seconds=[math]::Round(([DateTime]::UtcNow-$transition).TotalSeconds,2);rollback=$rollback}|ConvertTo-Json -Compress
    try { Stop-VerifiedWriter $old web } catch {
        Write-Warning 'The candidate is healthy and selected. Old web drain requires inspection before online capture.'
        throw
    }
    & (Join-Path $PSScriptRoot 'Get-RatRaceOnlineBackupInputs.ps1') -Environment Live | Out-Null
    Write-Output 'Both selected live writers report coordinated readiness. The previous web was sealed.'
} catch {
    $failure=$_
    if ($selected) {
        try {
            $health=Read-Web $layout.Port
            if ($health.status -eq 'ready' -and $health.release -eq $Release -and $health.features.registration) {
                throw [InvalidOperationException]::new('Healthy selected candidate retained; inspect remaining writer or preflight failure.')
            }
        } catch {
            if ($_.Exception.Message -like 'Healthy selected candidate retained*') { throw }
        }
    }
    if ($touchedWorker) {
        $current=Get-ScheduledTask -TaskName $worker.TaskName
        if ($current.State -eq 'Running' -and $current.Actions[0].Arguments.Contains($candidate)) {
            Stop-VerifiedWriter $current worker
        }
        if ((Get-ScheduledTask -TaskName $worker.TaskName).State -ne 'Running') {
            Register-ScheduledTask -TaskName $worker.TaskName -Xml $saved[$worker.TaskName] -Force | Out-Null
            Enable-ScheduledTask -TaskName $worker.TaskName | Out-Null
            Start-ScheduledTask -TaskName $worker.TaskName
        } else { Enable-ScheduledTask -TaskName $worker.TaskName | Out-Null }
    }
    if ($selected) {
        Enable-ScheduledTask -TaskName $old.TaskName | Out-Null
        if ((Get-ScheduledTask -TaskName $old.TaskName).State -ne 'Running') { Start-ScheduledTask -TaskName $old.TaskName }
        Wait-Web $oldPort $oldId $true | Out-Null
        Switch-Web $oldPort $oldId
    }
    if ($startedStandby) {
        $standby=Get-ScheduledTask -TaskName $spare.TaskName
        if ($standby.State -eq 'Running') { Stop-VerifiedWriter $standby web }
        Register-ScheduledTask -TaskName $spare.TaskName -Xml $saved[$spare.TaskName] -Force | Out-Null
    }
    if ($touchedWorker -or $startedStandby) {
        Wait-Web $layout.Port $oldId $true | Out-Null
        Write-Output 'Original live origin and worker readiness restored.'
    }
    throw $failure
} finally {
    if ($locked) { $mutex.ReleaseMutex() }
    $mutex.Dispose()
}
