param([Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{8}$')][string]$Release)
$ErrorActionPreference = 'Stop'
$root = 'G:\RatRace_Staging'
$backup = Join-Path $root 'backup-operations'
$releaseRoot = Join-Path $root "releases\$Release"
$bundle = Join-Path $backup "coordinated-$Release"
$runner = Join-Path $bundle 'deployment\windows\Run-RatRaceStagingBackup.ps1'
$names = @('RatRaceStagingBackup','RatRaceStagingBackupCheck')
$mutex = New-Object Threading.Mutex($false, 'Global\RatRaceStagingBackup')
$locked = $false
$changed = @()
$original = @{}
try {
    $locked = $mutex.WaitOne(0)
    if (!$locked) { throw 'Staging deployment or backup already active.' }
    if (Test-Path -LiteralPath $bundle) { throw 'The versioned staging backup bundle already exists.' }
    . (Join-Path $PSScriptRoot 'RatRaceProcessHelpers.ps1')
    $web = Get-RatRaceLayoutWebTask (Get-RatRaceStagingIngressLayout $root)
    if ((Get-RatRaceTaskPathArgument $web ReleaseRoot $root) -ne $releaseRoot) {
        throw 'The selected staging web release does not match the backup bundle.'
    }
    $plans = @{}
    foreach ($name in $names) {
        $task = Get-ScheduledTask -TaskName $name
        if ($task.State -eq 'Running' -or !$task.Settings.Enabled -or $task.Actions.Count -ne 1) {
            throw 'Expected an enabled idle staging backup task with one action.'
        }
        $action = $task.Actions[0]
        $line = $action.Arguments
        $match = [regex]::Match($line,'(?i)(?:^|\s)-File\s+"([^"]+)"')
        $mode = if ($name -eq $names[0]) {'Capture'} else {'Check'}
        if (!$match.Success -or $line -notmatch ("-Mode $mode\s*$")) { throw 'Unexpected staging backup action.' }
        $oldRunner = $match.Groups[1].Value
        if (!(Test-RatRacePathScope $oldRunner $backup) -or (Split-Path -Leaf $oldRunner) -ne 'Run-RatRaceStagingBackup.ps1') {
            throw 'Old staging backup runner is outside its protected bundle.'
        }
        $original[$name] = $action
        $settings = @{Execute=$action.Execute;Argument=$line.Replace('"' + $oldRunner + '"','"' + $runner + '"')}
        if ($action.WorkingDirectory) { $settings.WorkingDirectory=$action.WorkingDirectory }
        $plans[$name] = New-ScheduledTaskAction @settings
    }
    New-Item -ItemType Directory -Path $bundle | Out-Null
    & (Join-Path $PSScriptRoot 'Protect-RatRaceArtifact.ps1') -Path $bundle
    foreach ($directory in 'apps','deployment','scripts') {
        Copy-Item -LiteralPath (Join-Path $releaseRoot $directory) -Destination $bundle -Recurse
    }
    if (!(Test-Path -LiteralPath $runner -PathType Leaf)) { throw 'New backup runner is missing.' }
    foreach ($name in $names) {
        [IO.File]::WriteAllText((Join-Path $bundle ($name + '.rollback.xml')), (Export-ScheduledTask -TaskName $name))
        $changed += $name
        Set-ScheduledTask -TaskName $name -Action $plans[$name] | Out-Null
    }
    foreach ($name in $names) {
        $info = Get-ScheduledTaskInfo -TaskName $name
        [pscustomobject]@{task=$name;next_utc=$info.NextRunTime.ToUniversalTime().ToString('o');bundle=$bundle} | ConvertTo-Json -Compress
    }
} catch {
    foreach ($name in $changed) { Set-ScheduledTask -TaskName $name -Action $original[$name] | Out-Null }
    throw
} finally {
    if ($locked) { $mutex.ReleaseMutex() }
    $mutex.Dispose()
}
