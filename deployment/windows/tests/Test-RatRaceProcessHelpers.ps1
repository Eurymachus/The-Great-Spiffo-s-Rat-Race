$ErrorActionPreference = "Stop"
. (Join-Path $PSScriptRoot "..\RatRaceProcessHelpers.ps1")

function Assert-Equal($Expected, $Actual, $Message) {
    if ($Expected -ne $Actual) {
        throw "$Message Expected '$Expected', got '$Actual'."
    }
}

$processes = @(
    [pscustomobject]@{ ProcessId = 10; ParentProcessId = 1; CommandLine = 'powershell -File "G:\RatRace_Staging\releases\abc\deployment\windows\Start-RatRaceScheduledProcess.ps1" -Process Web' }
    [pscustomobject]@{ ProcessId = 11; ParentProcessId = 10; CommandLine = 'powershell -File "G:\RatRace_Staging\releases\abc\deployment\windows\Start-RatRaceProcess.ps1" -Process Web' }
    [pscustomobject]@{ ProcessId = 12; ParentProcessId = 11; CommandLine = 'python -m uvicorn config.asgi:application' }
    [pscustomobject]@{ ProcessId = 13; ParentProcessId = 1; CommandLine = '"G:\RatRace_Staging\venv\Scripts\python.exe" -m uvicorn config.asgi:application' }
    [pscustomobject]@{ ProcessId = 20; ParentProcessId = 1; CommandLine = 'powershell -File "G:\RatRace\releases\abc\deployment\windows\Start-RatRaceScheduledProcess.ps1" -Process Web' }
    [pscustomobject]@{ ProcessId = 30; ParentProcessId = 1; CommandLine = 'powershell C:\GSA\worker.ps1' }
    [pscustomobject]@{ ProcessId = 40; ParentProcessId = 1; CommandLine = 'python unrelated.py' }
    [pscustomobject]@{ ProcessId = 50; ParentProcessId = 1; CommandLine = '"G:\RatRace_Staging\venv\Scripts\python.exe" manage.py run_hosted_web --port 8002' }
)

$roots = @(Get-RatRaceDeploymentProcessRoots `
    -Processes $processes `
    -InstallationRoot 'G:\RatRace_Staging' `
    -PythonExecutable 'G:\RatRace_Staging\venv\Scripts\python.exe' `
    -Process Web)
Assert-Equal 3 $roots.Count "The staging wrapper and both orphaned web runtime forms should match."
if ($roots.ProcessId -notcontains 10 -or $roots.ProcessId -notcontains 13) {
    throw "The expected staging wrapper and orphaned runtime were not selected."
}

$tree = @(Get-RatRaceProcessTreeIds -Processes $processes -RootProcessIds $roots.ProcessId)
Assert-Equal 5 $tree.Count "The complete staging tree and both orphans should be selected."
foreach ($excluded in 20, 30, 40) {
    if ($tree -contains $excluded) {
        throw "Process $excluded escaped deployment scoping."
    }
}

Assert-Equal $true (Test-RatRacePathScope 'G:\RatRace_Staging\logs' 'G:\RatRace_Staging') "A child path should be accepted."
Assert-Equal $false (Test-RatRacePathScope 'G:\RatRace\logs' 'G:\RatRace_Staging') "Production should be rejected from staging scope."
$blocked = $false
try {
    Assert-RatRaceDeploymentStopped -Processes $processes -InstallationRoot 'G:\RatRace_Staging' -PythonExecutable 'G:\RatRace_Staging\venv\Scripts\python.exe'
} catch {
    $blocked = $true
}
Assert-Equal $true $blocked "Preparation must reject active staging processes."
Assert-RatRaceDeploymentStopped -Processes @($processes | Where-Object { $_.ProcessId -ge 20 -and $_.ProcessId -ne 50 }) `
    -InstallationRoot 'G:\RatRace_Staging' -PythonExecutable 'G:\RatRace_Staging\venv\Scripts\python.exe'
Write-Output "Rat Race process helper tests passed."
foreach ($scriptName in @('Install-RatRaceStagingStartup.ps1','New-RatRaceStagingEnvironment.ps1')) {
    $scriptText = [IO.File]::ReadAllText((Join-Path $PSScriptRoot "..\$scriptName"))
    if (-not $scriptText.Contains('G:\RatRace_Staging') -or $scriptText.Contains('G:\RatRace' + '\_Staging')) {
        throw "Incorrect staging root in $scriptName"
    }
}

# Both directions must isolate sibling installations, including orphan runtimes.
$isolationProcesses = @(
    [pscustomobject]@{ ProcessId=100; ParentProcessId=1; CommandLine='powershell -File "G:\RatRace\Start-RatRaceScheduledProcess.ps1" -Process Web' }
    [pscustomobject]@{ ProcessId=101; ParentProcessId=100; CommandLine='python -m uvicorn config.asgi:application' }
    [pscustomobject]@{ ProcessId=110; ParentProcessId=1; CommandLine='G:\RatRace\venv\Scripts\python.exe manage.py run_reference_update_worker' }
    [pscustomobject]@{ ProcessId=200; ParentProcessId=1; CommandLine='powershell -File "G:\RatRace_Staging\Start-RatRaceScheduledProcess.ps1" -Process Web' }
    [pscustomobject]@{ ProcessId=201; ParentProcessId=200; CommandLine='python -m uvicorn config.asgi:application' }
    [pscustomobject]@{ ProcessId=210; ParentProcessId=1; CommandLine='"G:\RatRace_Staging\venv\Scripts\python.exe" manage.py run_reference_update_worker' }
    [pscustomobject]@{ ProcessId=300; ParentProcessId=1; CommandLine='powershell -File G:\RatRace_Other\Start-RatRaceProcess.ps1 -Process Web' }
    [pscustomobject]@{ ProcessId=310; ParentProcessId=1; CommandLine='"G:\RatRace\venv\Scripts\python.exe.other" manage.py run_reference_update_worker' }
    [pscustomobject]@{ ProcessId=320; ParentProcessId=1; CommandLine='powershell -File X:\copy\G:\RatRace\Start-RatRaceProcess.ps1 -Process Web' }
    [pscustomobject]@{ ProcessId=330; ParentProcessId=1; CommandLine=$null }
)
foreach ($case in @(
    @{Root='g:\ratrace\'; Web=100; Worker=110; Child=101},
    @{Root='G:\RatRace_Staging'; Web=200; Worker=210; Child=201}
)) {
    $python = Join-Path $case.Root 'venv\Scripts\python.exe'
    foreach ($kind in 'Web','Worker','Any') {
        $selected = @(Get-RatRaceDeploymentProcessRoots -Processes $isolationProcesses -InstallationRoot $case.Root -PythonExecutable $python -Process $kind)
        $expected = if ($kind -eq 'Any') { @($case.Web,$case.Worker) } else { @($case[$kind]) }
        Assert-Equal ($expected -join ',') (($selected.ProcessId | Sort-Object) -join ',') "Exact $kind roots for $($case.Root)"
    }
    $tree = @(Get-RatRaceProcessTreeIds -Processes $isolationProcesses -RootProcessIds @($case.Web,$case.Worker))
    Assert-Equal ((@($case.Web,$case.Child,$case.Worker) | Sort-Object) -join ',') (($tree | Sort-Object) -join ',') 'Only selected descendants belong to the stop tree.'
    $others = @($isolationProcesses | Where-Object { $_.ProcessId -notin @($case.Web,$case.Child,$case.Worker) })
    Assert-RatRaceDeploymentStopped -Processes $others -InstallationRoot $case.Root -PythonExecutable $python
}
Write-Output 'Bidirectional live/staging process isolation tests passed.'

$ingress = @(
    [pscustomobject]@{hostname='tgsrr.com';service='http://127.0.0.1:8012'}
    [pscustomobject]@{hostname='www.tgsrr.com';service='http://127.0.0.1:8012'}
    [pscustomobject]@{hostname='dev.tgsrr.com';service='http://127.0.0.1:8005'}
)
Assert-Equal 8012 (Resolve-RatRaceLiveProxyPort $ingress) 'The parallel live proxy should be selected.'
$ingress[0].service = 'http://127.0.0.1:8010'
$blocked = $false
try { Resolve-RatRaceLiveProxyPort $ingress } catch { $blocked = $true }
Assert-Equal $true $blocked 'A split live route should block deployment and maintenance.'
$ingress[1].service = 'http://127.0.0.1:8010'
Assert-Equal 8010 (Resolve-RatRaceLiveProxyPort $ingress) 'The original live proxy should work after reversal.'
$ingress[0].service = 'http://127.0.0.1:8013'
$blocked = $false
try { Resolve-RatRaceLiveProxyPort $ingress } catch { $blocked = $true }
Assert-Equal $true $blocked 'A split extension route should block deployment and maintenance.'
$ingress[1].service = 'http://127.0.0.1:8013'
Assert-Equal 8013 (Resolve-RatRaceLiveProxyPort $ingress) 'The live extension should be selected after both routes move.'
$prior = Get-RatRaceLiveLayout 'G:\RatRace' 8012
$extension = Get-RatRaceLiveLayout 'G:\RatRace' 8013
Assert-Equal $false ($prior.State -eq $extension.State) 'The live extension must use an independent selector.'
Assert-Equal '8000,8014' ($extension.Slots -join ',') 'The extension must exclude the retired 8011 port.'
Assert-Equal 'RatRaceWeb,RatRaceWebExtension' ($extension.WebTasks -join ',') 'The extension must exclude the occupied alternate task.'
$ingress[0].service = 'http://127.0.0.1:8005'
$blocked = $false
try { Resolve-RatRaceLiveProxyPort $ingress } catch { $blocked = $true }
Assert-Equal $true $blocked 'Live tooling must reject the staging port.'
Write-Output 'Live ingress proxy selection tests passed.'
