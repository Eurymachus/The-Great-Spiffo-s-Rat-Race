param([Parameter(Mandatory=$true)][ValidateSet('Staging','Live')][string]$Environment)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'RatRaceProcessHelpers.ps1')
$staging = $Environment -eq 'Staging'
$root = if ($staging) {'G:\RatRace_Staging'} else {'G:\RatRace'}
$layout = if ($staging) { Get-RatRaceStagingIngressLayout $root } else { Get-RatRaceLiveIngressProxy $root }
$web = Get-RatRaceLayoutWebTask $layout
$workerName = if ($staging) {'RatRaceStagingWorker'} else {'RatRaceWorker'}
$worker = Get-ScheduledTask -TaskName $workerName
if (!$web.Settings.Enabled -or !$worker.Settings.Enabled) {
    throw 'Selected hosted writers must be enabled.'
}
Assert-RatRaceWorkerCompatibility $web $worker $root
$webEnvironment = Get-RatRaceTaskPathArgument $web EnvironmentFile $root
$workerEnvironment = Get-RatRaceTaskPathArgument $worker EnvironmentFile $root
$release = Get-RatRaceTaskPathArgument $web ReleaseRoot $root
$workerRelease = Get-RatRaceTaskPathArgument $worker ReleaseRoot $root
$python = Get-RatRaceTaskPathArgument $web PythonExecutable $root
if ($release -ne $workerRelease -or $python -ne (Get-RatRaceTaskPathArgument $worker PythonExecutable $root)) {
    throw 'Online capture requires matching web and worker releases and runtimes.'
}
$processes = @(Get-CimInstance Win32_Process)
foreach ($role in @('Web','Worker')) {
    $runtime = @(Get-RatRaceDeploymentProcessRoots -Processes $processes -InstallationRoot $root -PythonExecutable $python -Process $role)
    $configuration = if ($role -eq 'Web') {$webEnvironment} else {$workerEnvironment}
    if ($runtime.Count -ne 1 -or !$runtime[0].CommandLine.Contains($configuration) -or
        !$runtime[0].CommandLine.Contains($release) -or
        $runtime[0].CreationDate.ToUniversalTime() -lt (Get-Item -LiteralPath $configuration).LastWriteTimeUtc) {
        throw 'A running writer cannot be matched to its current protected configuration.'
    }
}
if (@(Get-RatRaceDeploymentProcessRoots -Processes $processes -InstallationRoot $root -PythonExecutable $python).Count -ne 2) {
    throw 'Unexpected hosted writer process.'
}
$hostName = if ($staging) {'dev.tgsrr.com'} else {'tgsrr.com'}
$health = Invoke-RestMethod "http://127.0.0.1:$($layout.Port)/health/ready/" -Headers @{
    Host=$hostName; 'X-Forwarded-Proto'='https'
} -TimeoutSec 5
if ($health.status -ne 'ready' -or !$health.checks.reference_worker -or
    !$health.file_checkpoint_coordination -or $health.release -ne (Split-Path -Leaf $release)) {
    throw 'The selected web release has not reported coordinated readiness.'
}
@{
    web_environment=$webEnvironment
    worker_environment=$workerEnvironment
    release_root=$release
    python=$python
} | ConvertTo-Json -Compress
