param(
    [Parameter(Mandatory=$true)][ValidateSet('Staging','Live')][string]$Environment,
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{7,40}$')][string]$CandidateRelease,
    [Parameter(Mandatory=$true)][ValidatePattern('^backup-\d{8}T\d{6}Z-[a-f0-9]+$')][string]$Checkpoint,
    [Parameter(Mandatory=$true)][string]$Repository,
    [ValidateRange(10,300)][int]$RecoveryPointHours = 30,
    [switch]$Rehearse,
    [switch]$SignupEmailCorrection,
    [switch]$ParticipantActivity,
    [switch]$WorkerDashboard,
    [switch]$AccountAudit,
    [switch]$StagingContentSecurityPolicy,
    [switch]$StagingIPPreview,
    [switch]$ContentSecurityPolicyAndIPPreview,
    [switch]$PrepareStagingExtension,
    [switch]$PrepareLiveExtension,
    [switch]$RetireStagingExtensionBaseline
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'RatRaceProcessHelpers.ps1')
$staging = $Environment -eq 'Staging'
if ($PrepareStagingExtension -and (!$staging -or $Rehearse)) {
    throw 'Extension preparation requires staging and leaves public ingress unchanged.'
}
if ($PrepareLiveExtension -and ($staging -or $Rehearse)) {
    throw 'Live extension preparation leaves public ingress unchanged.'
}
$prepareExtension = $PrepareStagingExtension -or $PrepareLiveExtension
if ($RetireStagingExtensionBaseline -and (!$staging -or $Rehearse -or $PrepareStagingExtension)) {
    throw 'Extension baseline retirement requires the selected staging extension.'
}
if (($StagingContentSecurityPolicy -or $StagingIPPreview) -and -not $staging) {
    throw 'The content security policy and IP preview trials are staging only.'
}
$root = if ($staging) {'G:\RatRace_Staging'} else {'G:\RatRace'}
$hostName = if ($staging) {'dev.tgsrr.com'} else {'tgsrr.com'}
$workerName = if ($staging) {'RatRaceStagingWorker'} else {'RatRaceWorker'}
$mutexName = if ($staging) {'Global\RatRaceStagingBackup'} else {'Global\RatRaceLiveMaintenance'}
$proxyPort = 8005
$slots = if ($staging) {8002,8006} else {8000,8011}
$proxyRoot = Join-Path $root 'origin-proxy'
$stateFile = Join-Path $proxyRoot 'slot.txt'
$proxy = Join-Path $proxyRoot 'rat-race-origin.mjs'
$node = (Get-Command node).Source
$headers = @{Host=$hostName;'X-Forwarded-Proto'='https'}
$candidate = Join-Path $root "releases\$CandidateRelease"
$correctionGate = Join-Path $candidate 'apps\website\.signup-email-correction-enabled'
$mutex = New-Object Threading.Mutex($false, $mutexName)

function Invoke-NodeSelection([int]$Port, [string]$Release) {
    & $node $proxy select $stateFile $proxyPort $slots[0] $slots[1] $Port $hostName $Release
    return ($LASTEXITCODE -eq 0)
}

function Wait-Web([int]$Port, [string]$Release) {
    $deadline = [DateTime]::UtcNow.AddSeconds(60)
    do {
        try {
            $ready = Invoke-RestMethod "http://127.0.0.1:$Port/health/ready/" -Headers $headers -TimeoutSec 3
            if ($ready.release -eq $Release -and $ready.checks.reference_worker) { return }
        } catch {}
        Start-Sleep -Milliseconds 400
    } while ([DateTime]::UtcNow -lt $deadline)
    throw "Web slot $Port did not report full readiness for $Release."
}

function Assert-LiveContentSecurityPolicy([int]$Port) {
    $signup = Invoke-WebRequest "http://127.0.0.1:$Port/signup/" -Headers $headers -TimeoutSec 8
    $resend = Invoke-WebRequest "http://127.0.0.1:$Port/resend/" -Headers $headers -TimeoutSec 8
    $policy = $signup.Headers['Content-Security-Policy'] -join ' '
    $nonce = [regex]::Match($policy, "'nonce-([A-Za-z0-9_-]+)'").Groups[1].Value
    $resendPolicy = $resend.Headers['Content-Security-Policy'] -join ' '
    if ($signup.StatusCode -ne 200 -or $resend.StatusCode -ne 200 -or
        $signup.Content -notmatch 'age_gate_submission' -or !$nonce -or
        -not $signup.Content.Contains('nonce="' + $nonce + '"') -or
        $policy -notmatch "object-src 'none'; base-uri 'none'" -or
        $policy -notmatch "script-src 'self' 'nonce-[A-Za-z0-9_-]+' https://challenges\.cloudflare\.com" -or
        $policy -notmatch 'frame-src https://challenges\.cloudflare\.com' -or
        $resendPolicy -notmatch 'script-src [^;]+ https://challenges\.cloudflare\.com' -or
        $resendPolicy -notmatch 'frame-src https://challenges\.cloudflare\.com' -or
        $resend.Content -notmatch 'https://challenges\.cloudflare\.com/turnstile/v0/api\.js') {
        throw 'Candidate did not serve expected signup CSP and Turnstile resources.'
    }
}

function Stop-WebTask([object]$Task) {
    $port = Get-RatRaceWebTaskPort $Task
    if ((Get-Content -LiteralPath $stateFile -Raw).Trim() -eq [string]$port) { throw 'Refusing to stop the selected origin.' }
    $control = Join-Path (Split-Path -Parent (Get-RatRaceTaskPathArgument $Task LogFile $root)) 'process-control'
    $descriptor = Join-Path $control 'web.json'
    $record = Get-Content -LiteralPath $descriptor -Raw | ConvertFrom-Json
    $proc = Get-CimInstance Win32_Process -Filter "ProcessId=$($record.pid)"
    if ($record.state -ne 'running' -or $record.token -notmatch '^[a-f0-9]{32}$' -or -not $proc -or
        $proc.CommandLine -notmatch [regex]::Escape($control) -or
        $proc.CommandLine -notmatch 'run_logged_process\.py.*--label\s+web(?:\s|$)' -or
        [Math]::Abs(($proc.CreationDate.ToUniversalTime()-([DateTimeOffset]$record.started_at).UtcDateTime).TotalSeconds) -gt 30) {
        throw 'Standby web process identity could not be verified.'
    }
    Disable-ScheduledTask -InputObject $Task | Out-Null
    [IO.File]::WriteAllText((Join-Path $control ($record.token+'.stop')),$record.token)
    $deadline=[DateTime]::UtcNow.AddSeconds(45)
    do {
        $receipt = Get-Content -LiteralPath $descriptor -Raw | ConvertFrom-Json
        if ($receipt.token -eq $record.token -and $receipt.state -eq 'exited' -and $receipt.exit_code -eq 0 -and
            -not (Get-NetTCPConnection -State Listen -LocalPort $port -ErrorAction SilentlyContinue)) {return}
        Start-Sleep -Milliseconds 400
    } while ([DateTime]::UtcNow -lt $deadline)
    throw "Previously selected web slot $port did not seal. The current origin remains selected."
}

function Assert-EligibleDiff([string]$Baseline) {
    if ($Baseline -notmatch '^[a-f0-9]{7,40}$') { throw 'Unexpected installed release identity.' }
    $paths = @(git -C $Repository diff --no-renames --name-only $Baseline $CandidateRelease --)
    if ($LASTEXITCODE -ne 0) { throw 'Could not compare the pinned source commits.' }
    $allowed = '^(docs/|deployment/windows/|scripts/(observe_staging_cutover|staging_backup|live_backup)\.py$|apps/website/[^/]+/(templates/|tests?[^/]*\.py$)|apps/website/config/health\.py$)'
    $signupPaths = @(
        'apps/website/registry/forms.py',
        'apps/website/registry/models.py',
        'apps/website/registry/tokens.py',
        'apps/website/registry/views.py',
        'apps/website/registry/migrations/0006_participant_verification_revision.py'
    )
    $activityPaths = @(
        'apps/website/config/settings.py',
        'apps/website/registry/activity.py',
        'apps/website/registry/admin.py',
        'apps/website/registry/models.py',
        'apps/website/registry/migrations/0007_participant_last_page_activity_at.py'
    )
    $auditPaths = @(
        'apps/website/config/account_audit.py',
        'apps/website/config/error_views.py',
        'apps/website/config/settings.py',
        'apps/website/config/settings_production.py',
        'apps/website/config/sign_in_challenge.py',
        'apps/website/config/sign_in_throttle.py',
        'apps/website/operations/management/commands/run_hosted_web.py',
        'apps/website/registry/verification_email.py',
        'apps/website/registry/views.py'
    )
    foreach ($path in $paths) {
        if ($path -notmatch $allowed -and !($SignupEmailCorrection -and $path -cin $signupPaths) -and
            !($ParticipantActivity -and $path -cin $activityPaths) -and
            !($WorkerDashboard -and $path -ceq 'apps/website/registry/admin_site.py') -and
            !($AccountAudit -and $path -cin $auditPaths) -and
            !($StagingIPPreview -and $path -ceq 'apps/website/config/ip_preview.py') -and
            !($ContentSecurityPolicyAndIPPreview -and $path -cin @(
                'apps/website/config/ip_preview.py',
                'apps/website/config/middleware.py',
                'apps/website/config/settings_windows_production.py',
                'apps/website/config/settings_windows_staging.py'
            )) -and
            !($StagingContentSecurityPolicy -and $path -cin @(
                'apps/website/config/middleware.py',
                'apps/website/config/settings_windows_staging.py'
            ))) {
            throw "Handoff does not support $path. Use the planned release process."
        }
    }
}

if (-not $mutex.WaitOne(0)) { throw 'Another deployment or backup is active.' }
$newTask = $null
$selected = $false
$copiedCorrectionGate = $false
try {
    if ($staging) {
        $layout = Get-RatRaceStagingIngressLayout $root
        $active = Get-RatRaceStagingWebTask $layout
        if ($PrepareStagingExtension) {
            if ($layout.Port -eq 8009 -or (Get-RatRaceWebTaskPort $active) -ne 8006) {
                throw 'Only the existing staging route with web 8006 selected can prepare the extension.'
            }
            $layout = Test-RatRaceProxyLayout (Get-RatRaceStagingLayout $root 8009)
        }
        $proxyPort = $layout.Port
        $proxy = $layout.Script
        $node = $layout.Node
        $stateFile = $layout.State
        $slots = $layout.Slots
    } else {
        $layout = Get-RatRaceLiveIngressProxy $root
        $active = Get-RatRaceLayoutWebTask $layout
        if ($PrepareLiveExtension) {
            if ($layout.Port -ne 8012 -or (Get-RatRaceWebTaskPort $active) -ne 8000) {
                throw 'Live extension preparation requires ingress 8012 with web 8000 selected.'
            }
            $layout = Test-RatRaceProxyLayout (Get-RatRaceLiveLayout $root 8013)
        }
        $proxyPort = $layout.Port
        $proxy = $layout.Script
        $node = $layout.Node
        $stateFile = $layout.State
        $slots = $layout.Slots
    }
    $worker = Get-ScheduledTask -TaskName $workerName
    if ($active.State -ne 'Running' -or $worker.State -ne 'Running') { throw 'Start from a healthy web and worker.' }
    $activePort = Get-RatRaceWebTaskPort $active
    if ($RetireStagingExtensionBaseline) {
        if ($proxyPort -ne 8009 -or $activePort -ne 8008 -or
            (Split-Path -Leaf (Get-RatRaceTaskPathArgument $active ReleaseRoot $root)) -ne $CandidateRelease) {
            throw 'The rehearsed extension web must be the selected public origin before retiring its baseline.'
        }
        Assert-RatRaceWorkerCompatibility $active $worker $root
        $python = Get-RatRaceTaskPathArgument $active PythonExecutable $root
        $verified = & $python (Join-Path $candidate 'scripts\staging_backup.py') check --root $root
        if ($LASTEXITCODE -or (Split-Path -Leaf $verified) -ne $Checkpoint) {
            throw 'The reviewed staging checkpoint did not verify.'
        }
        Wait-Web $proxyPort $CandidateRelease
        $public = Invoke-RestMethod "https://$hostName/health/ready/" -TimeoutSec 8
        if ($public.status -ne 'ready' -or $public.release -ne $CandidateRelease -or !$public.checks.reference_worker) {
            throw 'The public staging extension must be ready before retirement.'
        }
        $baseline = Get-ScheduledTask -TaskName 'RatRaceStagingWebAlternate'
        if ((Get-RatRaceWebTaskPort $baseline) -ne 8006 -or $baseline.State -ne 'Running') {
            throw 'Unexpected staging extension baseline task.'
        }
        if ((Get-RatRaceStagingIngressLayout $root).Port -ne 8009) { throw 'Staging ingress changed.' }
        Stop-WebTask $baseline
        Wait-Web $proxyPort $CandidateRelease
        Write-Output 'Staging baseline 8006 exited cooperatively. The extension remains selected.'
        return
    }
    $idle = @($slots | Where-Object {$_ -ne $activePort})
    if ($idle.Count -ne 1 -or (Get-NetTCPConnection -State Listen -LocalPort $idle[0] -ErrorAction SilentlyContinue)) { throw 'No idle supported web slot.' }
    $idlePort = [int]$idle[0]
    $name = $layout.WebTasks[[Array]::IndexOf($slots, $idlePort)]
    $existing = Get-ScheduledTask -TaskName $name -ErrorAction SilentlyContinue
    if ($existing -and ($existing.State -eq 'Running' -or $existing.Settings.Enabled -or
        (Get-RatRaceWebTaskPort $existing) -ne $idlePort)) {
        throw 'Standby task is enabled, running, or assigned to a different port.'
    }
    if (Get-NetTCPConnection -LocalPort $idlePort -State Established -ErrorAction SilentlyContinue) {
        throw 'The standby port still owns established connections.'
    }
    $priorRoot = Get-RatRaceTaskPathArgument $active ReleaseRoot $root
    $priorRelease = Split-Path -Leaf $priorRoot
    $workerRelease = Split-Path -Leaf (Get-RatRaceTaskPathArgument $worker ReleaseRoot $root)
    $priorGate = Join-Path $priorRoot 'apps\website\.signup-email-correction-enabled'
    $enableCorrectionAfterDrain = $SignupEmailCorrection -or (Test-Path -LiteralPath $priorGate -PathType Leaf)
    if ($enableCorrectionAfterDrain -and (Test-Path -LiteralPath $correctionGate)) {
        throw 'The candidate correction gate must be absent before handoff.'
    }
    Assert-EligibleDiff $priorRelease
    Assert-EligibleDiff $workerRelease
    $preserveActiveCorrection = ($WorkerDashboard -or $AccountAudit -or $prepareExtension) -and !$Rehearse -and (Test-Path -LiteralPath $priorGate -PathType Leaf)
    if ($preserveActiveCorrection) {
        $verificationPaths = @('apps/website/registry/tokens.py','apps/website/registry/models.py')
        if (!$AccountAudit) { $verificationPaths += 'apps/website/registry/views.py' }
        git -C $Repository diff --quiet $priorRelease $CandidateRelease -- @verificationPaths
        if ($LASTEXITCODE) { throw 'The reviewed handoff changes verification compatibility.' }
        $enableCorrectionAfterDrain = $false
    }
    Assert-RatRaceWorkerCompatibility $active $worker $root
    $python = Get-RatRaceTaskPathArgument $active PythonExecutable $root
    if ($python -ne (Get-RatRaceTaskPathArgument $worker PythonExecutable $root)) { throw 'Web and worker dependency environments differ.' }
    $envFile = Get-RatRaceTaskPathArgument $active EnvironmentFile $root
    $backupRoot = if ($staging) { Join-Path $root 'backups' } else { Join-Path $root 'backup-operations\packages' }
    $scripting = Join-Path $candidate 'scripts'
    $verified = & $python -c 'import sys; sys.path.insert(0,sys.argv[1]); from pathlib import Path; from staging_backup import verify_latest; print(verify_latest(Path(sys.argv[2]),max_age_hours=int(sys.argv[3])))' $scripting $backupRoot $RecoveryPointHours
    if ($LASTEXITCODE -or (Split-Path -Leaf $verified) -ne $Checkpoint) { throw 'The latest recovery checkpoint did not verify or is not the reviewed package.' }
    Wait-Web $activePort $priorRelease
    if ((Get-Content -LiteralPath $stateFile -Raw).Trim() -ne [string]$activePort) { throw 'The proxy is not serving the active slot.' }
    $probe = Invoke-WebRequest "https://$hostName/health/ready/?handoff=$([guid]::NewGuid())" -NoProxy -TimeoutSec 8
    if ($probe.Headers['X-RatRace-Origin-Proxy'] -ne '1' -or ($probe.Content | ConvertFrom-Json).release -ne $priorRelease) {
        throw 'Public traffic is not reaching the prepared proxy and current release.'
    }

    $attemptId = [Guid]::NewGuid().ToString('N').Substring(0, 8)
    $slotRoot = Join-Path $proxyRoot "web-$idlePort-$CandidateRelease-$attemptId"
    if (Test-Path -LiteralPath $slotRoot) { throw 'Candidate slot files already exist.' }
    New-Item -ItemType Directory -Path $slotRoot | Out-Null
    $candidateEnv = Join-Path $slotRoot 'web.env'
    Copy-Item -LiteralPath $envFile -Destination $candidateEnv
    $setter = Join-Path $candidate 'deployment\windows\Set-RatRaceEnvironmentValue.ps1'
    & $setter -EnvironmentFile $candidateEnv -Name RELEASE_ID -Value $CandidateRelease
    & $setter -EnvironmentFile $candidateEnv -Name RATRACE_COMPATIBLE_WORKER_RELEASE -Value $workerRelease
    & (Join-Path $candidate 'deployment\windows\Import-RatRaceEnvironment.ps1') -EnvironmentFile $candidateEnv
    $plan = & $python (Join-Path $candidate 'apps\website\manage.py') migrate --plan
    if ($LASTEXITCODE) { throw 'Could not inspect the candidate migration plan.' }
    if (-not ($plan -match '^\s*No planned migration operations\.$')) {
        if ($ContentSecurityPolicyAndIPPreview -or $prepareExtension) {
            throw 'This handoff requires an empty migration plan.'
        }
        $migration = $null
        switch -CaseSensitive ($plan.Trim() -join '|') {
            'Planned operations:|registry.0006_participant_verification_revision|Add field verification_revision to participant' {
                if ($SignupEmailCorrection) { $migration = '0006_participant_verification_revision' }
            }
            'Planned operations:|registry.0007_participant_last_page_activity_at|Add field last_page_activity_at to participant' {
                if ($ParticipantActivity) { $migration = '0007_participant_last_page_activity_at' }
            }
        }
        if (!$migration) {
            throw 'Candidate requires an unreviewed migration.'
        }
        $priorPgOptions = $env:PGOPTIONS
        try {
            $env:PGOPTIONS = "$priorPgOptions -c lock_timeout=250ms -c statement_timeout=2000ms".Trim()
            & $python (Join-Path $candidate 'apps\website\manage.py') migrate registry $migration --noinput
            if ($LASTEXITCODE) { throw 'Bounded migration failed. The original web slot remains selected.' }
        } finally {
            $env:PGOPTIONS = $priorPgOptions
        }
        Wait-Web $activePort $priorRelease
    }
    $runner = Join-Path $candidate 'deployment\windows\Start-RatRaceScheduledProcess.ps1'
    $databasePort = if ($staging) {5433} else {5432}
    $log = Join-Path $slotRoot 'web.log'
    $arguments = '-NoProfile -ExecutionPolicy Bypass -File "{0}" -Process Web -ReleaseRoot "{1}" -EnvironmentFile "{2}" -PythonExecutable "{3}" -LogFile "{4}" -Port {5} -DatabasePort {6}' -f $runner,$candidate,$candidateEnv,$python,$log,$idlePort,$databasePort
    $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument $arguments
    if ($Rehearse) {
        $failureArguments = $arguments.Replace($candidateEnv, (Join-Path $slotRoot 'missing-for-rehearsal.env'))
        $failureAction = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument $failureArguments
        $newTask = Register-ScheduledTask -TaskName $name -Action $failureAction -Principal $active.Principal -Force
        $previousRun = (Get-ScheduledTaskInfo -TaskName $name).LastRunTime
        Start-ScheduledTask -InputObject $newTask
        $failureDeadline=[DateTime]::UtcNow.AddSeconds(30)
        do {
            $result=Get-ScheduledTaskInfo -TaskName $name
            if ($result.LastRunTime -gt $previousRun -and (Get-ScheduledTask -TaskName $name).State -ne 'Running') {break}
            Start-Sleep -Milliseconds 400
        } while ([DateTime]::UtcNow -lt $failureDeadline)
        if ($result.LastRunTime -le $previousRun -or $result.LastTaskResult -eq 0 -or
            (Get-ScheduledTask -TaskName $name).State -eq 'Running') {throw 'The intentionally broken startup did not exit as expected.'}
        if (Invoke-NodeSelection $idlePort $CandidateRelease) {throw 'The failed candidate was selected.'}
        if ((Get-Content -LiteralPath $stateFile -Raw).Trim() -ne [string]$activePort) {throw 'The failed candidate displaced the old origin.'}
        Wait-Web $activePort $priorRelease
        Write-Output "Failed-start rehearsal: candidate task exited with $($result.LastTaskResult), selection was refused, and old web stayed ready."
    }
    $newTask = Register-ScheduledTask -TaskName $name -Action $action -Trigger (New-ScheduledTaskTrigger -AtStartup) -Principal $active.Principal -Settings $active.Settings -Force
    Enable-ScheduledTask -InputObject $newTask | Out-Null
    Assert-RatRaceWorkerCompatibility $newTask $worker $root
    if ($preserveActiveCorrection) {
        # Both web slots use the same verified correction rules.
        $gateFile = [IO.File]::Open($correctionGate, [IO.FileMode]::CreateNew)
        $gateFile.Dispose()
        $copiedCorrectionGate = $true
    }
    Start-ScheduledTask -InputObject $newTask
    Wait-Web $idlePort $CandidateRelease
    if ($PrepareStagingExtension -and (Get-RatRaceStagingIngressLayout $root).Port -eq 8009) {
        throw 'Extension received public ingress before independent selection was ready.'
    }
    if ($PrepareLiveExtension -and (Get-RatRaceLiveIngressProxy $root).Port -ne 8012) {
        throw 'Live ingress changed before the extension was ready.'
    }
    if (!$staging -and $ContentSecurityPolicyAndIPPreview) {
        Assert-LiveContentSecurityPolicy $idlePort
        Write-Output 'Candidate signup, CSP nonce and Turnstile allowances passed before selection.'
    }
    if (-not (Invoke-NodeSelection $idlePort $CandidateRelease)) { throw 'Candidate selection was refused.' }
    $selected = $true
    Write-Output "Selected $CandidateRelease on $idlePort with existing worker $workerRelease."
    if ($prepareExtension) {
        Wait-Web $proxyPort $CandidateRelease
        Write-Output 'Extension is ready on its independent selector; the existing web task and public route remain in service.'
        return
    }
    Start-Sleep -Seconds 30
    Wait-Web $proxyPort $CandidateRelease
    if ($Rehearse) {
        if (-not (Invoke-NodeSelection $activePort $priorRelease)) { throw 'Rehearsal rollback was refused.' }
        $selected = $false
        Start-Sleep -Seconds 30
        Stop-WebTask $newTask
        Write-Output "Rehearsal reverted to $priorRelease on $activePort; the old worker never restarted."
    } else {
        Stop-WebTask $active
        if ($enableCorrectionAfterDrain) {
            Wait-Web $proxyPort $CandidateRelease
            $gateFile = [IO.File]::Open($correctionGate, [IO.FileMode]::CreateNew)
            $gateFile.Dispose()
            Write-Output 'Old verification process drained. Signup email correction is enabled.'
        }
    }
} catch {
    if ($selected -and (Invoke-NodeSelection $activePort $priorRelease)) { $selected = $false }
    if ($newTask -and -not $selected -and (Get-ScheduledTask -TaskName $newTask.TaskName).State -eq 'Running') {
        Stop-WebTask $newTask
    }
    if ($copiedCorrectionGate -and !$selected) {
        Remove-Item -LiteralPath $correctionGate
    }
    throw
} finally {
    $mutex.ReleaseMutex()
    $mutex.Dispose()
}
