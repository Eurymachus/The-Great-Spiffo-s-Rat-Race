$ErrorActionPreference = 'Stop'
$root = 'G:\RatRace_Staging'
. (Join-Path $PSScriptRoot 'RatRaceProcessHelpers.ps1')
$ingress = Get-RatRaceStagingIngressLayout $root
$active = Get-RatRaceStagingWebTask $ingress
$layout = Get-RatRaceStagingLayout $root 8009
$bundle = Split-Path -Parent $layout.Script
if ($ingress.Port -eq $layout.Port -or (Get-RatRaceWebTaskPort $active) -ne 8006) {
    throw 'The extension must start out of rotation with staging web 8006 selected.'
}
if ((Test-Path -LiteralPath $bundle) -or (Get-ScheduledTask -TaskName $layout.ProxyTask -ErrorAction SilentlyContinue) -or
    (Get-NetTCPConnection -LocalPort $layout.Port -ErrorAction SilentlyContinue)) {
    throw 'Extension bundle, task, or port is already in use.'
}
if ((Get-Item -LiteralPath (Split-Path -Parent $bundle) -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
    throw 'Redirected staging origin directory.'
}
$oldTask = Get-ScheduledTask -TaskName $ingress.ProxyTask
New-Item -ItemType Directory -Path $bundle | Out-Null
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'rat-race-origin.mjs') -Destination $layout.Script
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Start-RatRaceStagingExtensionProxy.ps1') -Destination $bundle
& $ingress.Node (Join-Path $PSScriptRoot 'build-origin-maintenance.mjs') $bundle
if ($LASTEXITCODE) { throw 'Could not build the extension fallback.' }
[IO.File]::WriteAllText($layout.State,'8006')
$runner = Join-Path $bundle 'Start-RatRaceStagingExtensionProxy.ps1'
$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument (
    '-NoProfile -ExecutionPolicy Bypass -File "{0}" -NodeExecutable "{1}"' -f $runner,$ingress.Node
)
$task = Register-ScheduledTask -TaskName $layout.ProxyTask -Action $action -Principal $oldTask.Principal -Settings $oldTask.Settings -Trigger (New-ScheduledTaskTrigger -AtStartup)
Start-ScheduledTask -InputObject $task
$deadline = (Get-Date).AddSeconds(20)
do {
    try {
        $null = Test-RatRaceStagingProxy $layout
        $r = Invoke-RestMethod 'http://127.0.0.1:8009/health/ready/' -Headers @{
            Host='dev.tgsrr.com'; 'X-Forwarded-Proto'='https'
        } -TimeoutSec 3
        $release = Split-Path -Leaf (Get-RatRaceTaskPathArgument $active ReleaseRoot $root)
        if ($r.status -eq 'ready' -and $r.release -eq $release -and $r.checks.reference_worker) {
            Write-Output "Staging extension proxy ready on 8009, initially routing to 8006 ($release)."
            exit 0
        }
    } catch {}
    Start-Sleep -Milliseconds 400
} while ((Get-Date) -lt $deadline)
throw 'Staging extension did not report readiness; existing public ingress was not changed.'
