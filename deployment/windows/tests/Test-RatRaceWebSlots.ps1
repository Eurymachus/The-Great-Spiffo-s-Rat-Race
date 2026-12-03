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
    Write-Output 'Alternate-slot port and retained-worker environment checks passed.'
} finally {
    Remove-Item -LiteralPath $webEnv,$workerEnv -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $root -Force
}
