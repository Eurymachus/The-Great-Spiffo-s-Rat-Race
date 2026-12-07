param([string]$Bundle = (Split-Path -Parent $PSScriptRoot), [string]$Runner,
      [ValidateSet('Busy','Stale','Abandoned','Unexpected')][string]$Scenario='Busy')
$ErrorActionPreference = 'Stop'
. (Join-Path $Bundle 'RatRaceBackupCheckContention.ps1')
$fixture = @{
    runState='Running'; start=[DateTime]::UtcNow.AddMinutes(-15)
    captureState='success'; checkState='success'; packageExists=$true
    package='backup-' + [DateTime]::UtcNow.AddHours(-2).ToString("yyyyMMdd'T'HHmmss'Z'") + '-1234'
}
function Get-ScheduledTask { @{State=$fixture.runState; Settings=@{Enabled=$true}} }
function Get-ScheduledTaskInfo { @{LastRunTime=$fixture.start} }
function Get-Content {
    param($LiteralPath,[switch]$Raw)
    switch (Split-Path -Leaf $LiteralPath) {
        'capture-status.json' { @{state=$fixture.captureState} | ConvertTo-Json }
        'check-status.json' { @{state=$fixture.checkState;detail=@{package=$fixture.package}} | ConvertTo-Json }
        default { throw 'Unexpected file read.' }
    }
}
function Test-Path {
    param($LiteralPath,$PathType)
    if ($Scenario -eq 'Abandoned' -and (Split-Path -Leaf $LiteralPath) -eq 'backup-operations') {
        return $false
    }
    if ((Split-Path -Leaf $LiteralPath) -ne 'artifact.json') { throw 'Unexpected path probe.' }
    $fixture.packageExists
}
function Assert-Decision([bool]$Expected) {
    if ((Test-RatRaceBackupCheckContention TestCapture 'C:\test' 'C:\test') -ne $Expected) {
        throw "Wrong contention classification, expected $Expected."
    }
}
$timer = [Diagnostics.Stopwatch]::StartNew()
Assert-Decision $true
$timer.Stop()
$fixture.checkState = 'failed'; Assert-Decision $false
$fixture.checkState = 'success'; $fixture.captureState='failed'; Assert-Decision $false
$fixture.captureState='running'; Assert-Decision $true
$fixture.runState='Ready'; Assert-Decision $false
$fixture.runState='Running'; $fixture.start=[DateTime]::UtcNow.AddMinutes(-61); Assert-Decision $false
$fixture.start=[DateTime]::UtcNow.AddMinutes(-15)
$oldPackage=$fixture.package
$fixture.package='backup-' + [DateTime]::UtcNow.AddHours(-31).ToString("yyyyMMdd'T'HHmmss'Z'") + '-1234'
Assert-Decision $false
$fixture.package=$oldPackage; $fixture.packageExists=$false; Assert-Decision $false
[pscustomobject]@{cases=8;busy_metadata_ms=$timer.Elapsed.TotalMilliseconds} | ConvertTo-Json -Compress
if ($Runner) {
    $fixture.packageExists=$true
    if ($Scenario -eq 'Stale') {
        $fixture.package='backup-' + [DateTime]::UtcNow.AddHours(-31).ToString("yyyyMMdd'T'HHmmss'Z'") + '-1234'
    }
    $observedEvents=[Collections.Generic.List[int]]::new()
    function New-Object {
        param($TypeName,$ArgumentList)
        if ($TypeName -ne 'Threading.Mutex') { throw 'Unexpected object construction.' }
        $mutex=[pscustomobject]@{}
        Add-Member -InputObject $mutex -MemberType ScriptMethod -Name WaitOne -Value {
            param($milliseconds)
            if ($milliseconds -ne 0) { throw 'Contended check waited.' }
            if ($Scenario -eq 'Abandoned') { throw [Threading.AbandonedMutexException]::new() }
            if ($Scenario -eq 'Unexpected') { throw [UnauthorizedAccessException]::new() }
            return $false
        }
        Add-Member -InputObject $mutex -MemberType ScriptMethod -Name ReleaseMutex -Value {
            if ($Scenario -ne 'Abandoned') { throw 'Unowned mutex released.' }
        }
        Add-Member -InputObject $mutex -MemberType ScriptMethod -Name Dispose -Value {}
        $mutex
    }
    function Write-EventLog {
        param($LogName,$Source,$EntryType,$EventId,$Message)
        $observedEvents.Add($EventId)
    }
    function Set-Content { throw 'Busy check attempted to overwrite a receipt.' }
    function Move-Item { throw 'Busy check attempted to overwrite a receipt.' }
    $global:LASTEXITCODE = 0
    $timer.Restart()
    & $Runner -Mode Check
    $timer.Stop()
    $event = if ($Scenario -eq 'Busy') {4102} else {4101}
    $expectedExit = if ($Scenario -eq 'Busy') {0} else {1}
    if ($LASTEXITCODE -ne $expectedExit) { throw "Wrong runner exit code: $LASTEXITCODE." }
    if ($observedEvents.Count -ne 1 -or $observedEvents[0] -ne $event) { throw "Wrong event. Observed $observedEvents." }
    [pscustomobject]@{scenario=$Scenario;runner_ms=$timer.Elapsed.TotalMilliseconds;event=$event;exit_code=$expectedExit;receipt_writes=0} | ConvertTo-Json -Compress
}
