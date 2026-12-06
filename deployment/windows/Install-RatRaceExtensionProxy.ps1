param([Parameter(Mandatory=$true)][ValidateSet('Staging','Live')][string]$Environment)
$ErrorActionPreference = 'Stop'
$staging = $Environment -eq 'Staging'
$root = if ($staging) { 'G:\RatRace_Staging' } else { 'G:\RatRace' }
. (Join-Path $PSScriptRoot 'RatRaceProcessHelpers.ps1')
$ingress = if ($staging) { Get-RatRaceStagingIngressLayout $root } else { Get-RatRaceLiveIngressProxy $root }
$active = Get-RatRaceLayoutWebTask $ingress
$layout = if ($staging) { Get-RatRaceStagingLayout $root 8009 } else { Get-RatRaceLiveLayout $root 8013 }
$hostname = if ($staging) { 'dev.tgsrr.com' } else { 'tgsrr.com' }
$baseline = $layout.Slots[0]
$bundle = Split-Path -Parent $layout.Script
if ($ingress.Port -eq $layout.Port -or (Get-RatRaceWebTaskPort $active) -ne $baseline) {
    throw 'The extension must start out of rotation with its baseline selected.'
}
if ((Test-Path -LiteralPath $bundle) -or (Get-ScheduledTask -TaskName $layout.ProxyTask -ErrorAction SilentlyContinue) -or
    (Get-NetTCPConnection -LocalPort $layout.Port -ErrorAction SilentlyContinue)) {
    throw 'Extension bundle, task, or port is already in use.'
}
if ((Get-Item -LiteralPath (Split-Path -Parent $bundle) -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
    throw 'Redirected origin directory.'
}
$oldTask = Get-ScheduledTask -TaskName $ingress.ProxyTask
New-Item -ItemType Directory -Path $bundle | Out-Null
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'rat-race-origin.mjs') -Destination $layout.Script
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Start-RatRaceExtensionProxy.ps1') -Destination $bundle
& $ingress.Node (Join-Path $PSScriptRoot 'build-origin-maintenance.mjs') $bundle
if ($LASTEXITCODE) { throw 'Could not build the extension fallback.' }
[IO.File]::WriteAllText($layout.State,[string]$baseline)
$runner = Join-Path $bundle 'Start-RatRaceExtensionProxy.ps1'
$action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument (
    '-NoProfile -ExecutionPolicy Bypass -File "{0}" -Environment {1} -NodeExecutable "{2}"' -f $runner,$Environment,$ingress.Node
)
$task = Register-ScheduledTask -TaskName $layout.ProxyTask -Action $action -Principal $oldTask.Principal -Settings $oldTask.Settings -Trigger (New-ScheduledTaskTrigger -AtStartup)
Start-ScheduledTask -InputObject $task
$deadline = (Get-Date).AddSeconds(20)
do {
    try {
        $null = Test-RatRaceProxyLayout $layout
        $r = Invoke-RestMethod "http://127.0.0.1:$($layout.Port)/health/ready/" -Headers @{
            Host=$hostname; 'X-Forwarded-Proto'='https'
        } -TimeoutSec 3
        $release = Split-Path -Leaf (Get-RatRaceTaskPathArgument $active ReleaseRoot $root)
        if ($r.status -eq 'ready' -and $r.release -eq $release -and $r.checks.reference_worker) {
            Write-Output "$Environment extension proxy ready on $($layout.Port), initially routing to $baseline ($release)."
            exit 0
        }
    } catch {}
    Start-Sleep -Milliseconds 400
} while ((Get-Date) -lt $deadline)
throw 'Extension did not report readiness; existing public ingress was not changed.'
