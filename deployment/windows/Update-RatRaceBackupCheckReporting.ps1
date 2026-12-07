param([Parameter(Mandatory=$true)][ValidateSet('Staging','Live')][string]$Environment)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'RatRaceProcessHelpers.ps1')
$isStage = $Environment -eq 'Staging'
$root = if ($isStage) {'G:\RatRace_Staging'} else {'G:\RatRace'}
$state = Join-Path $root 'backup-operations'
$taskName = if ($isStage) {'RatRaceStagingBackupCheck'} else {'RatRaceLiveBackupCheck'}
$runnerName = if ($isStage) {'Run-RatRaceStagingBackup.ps1'} else {'Run-RatRaceLiveBackup.ps1'}
$mutexName = if ($isStage) {'Global\RatRaceStagingBackup'} else {'Global\RatRaceLiveMaintenance'}
$mutex = New-Object Threading.Mutex($false,$mutexName)
$locked = $false
$changed = $false
try {
    $locked = $mutex.WaitOne(0)
    if (!$locked) { throw 'Backup or deployment is active.' }
    $task=Get-ScheduledTask -TaskName $taskName
    if (!$task.Settings.Enabled -or $task.State -ne 'Ready' -or $task.Actions.Count -ne 1) {
        throw 'Expected an enabled idle integrity check.'
    }
    $prior=$task.Actions[0]
    $oldRunner=[regex]::Match($prior.Arguments,'(?i)(?:^|\s)-File\s+"([^"]+)"').Groups[1].Value
    $oldRoot=Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $oldRunner))
    if (!(Test-RatRacePathScope $oldRunner $state) -or (Split-Path -Leaf $oldRunner) -ne $runnerName -or
        $prior.Arguments -notmatch '-Mode Check\s*$') { throw 'Unexpected current integrity check action.' }
    $newRoot=Join-Path $state 'check-reporting-c387c8ef'
    if (Test-Path -LiteralPath $newRoot) {throw 'Reporting bundle already exists.'}
    New-Item -ItemType Directory -Path $newRoot | Out-Null
    & (Join-Path $PSScriptRoot 'Protect-RatRaceArtifact.ps1') -Path $newRoot
    foreach ($dir in 'deployment','scripts') {
        Copy-Item -LiteralPath (Join-Path $oldRoot $dir) -Destination $newRoot -Recurse
    }
    $windows=Join-Path $newRoot 'deployment\windows'
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot $runnerName) -Destination $windows -Force
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'RatRaceBackupCheckContention.ps1') -Destination $windows
    $newRunner=Join-Path $windows $runnerName
    $xml=Export-ScheduledTask -TaskName $taskName
    [IO.File]::WriteAllText((Join-Path $newRoot 'check.rollback.xml'),$xml)
    $parameters=@{Execute=$prior.Execute; Argument=$prior.Arguments.Replace('"'+$oldRunner+'"','"'+$newRunner+'"')}
    if ($prior.WorkingDirectory) {$parameters.WorkingDirectory=$prior.WorkingDirectory}
    $action=New-ScheduledTaskAction @parameters
    $changed=$true
    Set-ScheduledTask -TaskName $taskName -Action $action | Out-Null
    [xml]$before=$xml
    [xml]$after=Export-ScheduledTask -TaskName $taskName
    foreach($section in 'Triggers','Principals','Settings') {
        if ($before.Task.$section.OuterXml -cne $after.Task.$section.OuterXml) {throw "Unexpected task $section change."}
    }
    $next=(Get-ScheduledTaskInfo -TaskName $taskName).NextRunTime.ToUniversalTime().ToString('o')
    [pscustomobject]@{Task=$taskName;Runner=$newRunner;NextUtc=$next} | ConvertTo-Json -Compress
} catch {
    if ($changed) {Set-ScheduledTask -TaskName $taskName -Action $prior | Out-Null}
    throw
} finally {
    if ($locked) {$mutex.ReleaseMutex()}
    $mutex.Dispose()
}
