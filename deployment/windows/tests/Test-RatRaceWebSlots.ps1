$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot '..\RatRaceProcessHelpers.ps1')

$root = Join-Path ([IO.Path]::GetTempPath()) ("rat-race-slot-test-" + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $root | Out-Null
try {
    $webEnv = Join-Path $root 'web.env'
    $workerEnv = Join-Path $root 'worker.env'
    @('RELEASE_ID=85c6550', 'POSTGRES_PORT=5433') | Set-Content -LiteralPath $workerEnv
    @('RELEASE_ID=715d2fd', 'POSTGRES_PORT=5433', 'RATRACE_COMPATIBLE_WORKER_RELEASE=85c6550') | Set-Content -LiteralPath $webEnv
    $web = [pscustomobject]@{Actions = @([pscustomobject]@{
        Arguments = '-Process Web -Port 8006 -EnvironmentFile "{0}" -ReleaseRoot "{1}\releases\715d2fd"' -f $webEnv, $root
    })}
    $worker = [pscustomobject]@{Actions = @([pscustomobject]@{
        Arguments = '-Process Worker -Port 8002 -EnvironmentFile "{0}" -ReleaseRoot "{1}\releases\85c6550"' -f $workerEnv, $root
    })}
    if ((Get-RatRaceWebTaskPort $web) -ne 8006) { throw 'Backup readiness port did not follow the web slot.' }
    Assert-RatRaceWorkerCompatibility $web $worker $root
    foreach ($invalid in @(
        @('RELEASE_ID=715d2fd','POSTGRES_PORT=5433','RATRACE_COMPATIBLE_WORKER_RELEASE=884b5b8'),
        @('RELEASE_ID=715d2fd','POSTGRES_PORT=5432','RATRACE_COMPATIBLE_WORKER_RELEASE=85c6550')
    )) {
        $invalid | Set-Content -LiteralPath $webEnv
        $rejected = $false
        try { Assert-RatRaceWorkerCompatibility $web $worker $root } catch { $rejected = $true }
        if (-not $rejected) { throw 'Incompatible worker environment was accepted.' }
    }
    $primaryLayout = Get-RatRaceStagingLayout $root 8007
    $extension = Get-RatRaceStagingLayout $root 8009
    if ($extension.State -eq $primaryLayout.State -or
        ($extension.Slots -join ',') -ne '8006,8008' -or
        ($extension.WebTasks -join ',') -ne 'RatRaceStagingWebAlternate,RatRaceStagingWebExtension') {
        throw 'Extension must have an independent selector and explicitly scoped tasks.'
    }
    $route = [pscustomobject]@{hostname='dev.tgsrr.com'; service='http://127.0.0.1:8009'}
    if ((Resolve-RatRaceStagingProxyPort @($route)) -ne 8009) { throw 'Extension route was not accepted.' }
    foreach ($inputRoutes in @(
        @($route,$route),
        @([pscustomobject]@{hostname='dev.tgsrr.com'; service='http://127.0.0.1:8012'})
    )) {
        $rejected = $false
        try { $null = Resolve-RatRaceStagingProxyPort $inputRoutes } catch { $rejected = $true }
        if (!$rejected) { throw 'Unverified or ambiguous staging routing was accepted.' }
    }
    New-Item -ItemType Directory -Path (Split-Path -Parent $extension.State) | Out-Null
    try {
        Set-Content -LiteralPath $extension.State -Value '8002'
        $rejected = $false
        try { $null = Get-RatRaceStagingWebTask $extension } catch {
            $rejected = $_.Exception.Message -eq 'Selected staging web port is outside the active layout.'
        }
        if (!$rejected) { throw 'Extension accepted a slot outside its supervised pair.' }
    } finally {
        Remove-Item -LiteralPath $extension.State
        Remove-Item -LiteralPath (Split-Path -Parent $extension.State)
        Remove-Item -LiteralPath (Split-Path -Parent (Split-Path -Parent $extension.State))
    }
    Write-Output 'Slot, extension routing and retained-worker environment checks passed.'
} finally {
    Remove-Item -LiteralPath $webEnv,$workerEnv -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $root -Force
}
