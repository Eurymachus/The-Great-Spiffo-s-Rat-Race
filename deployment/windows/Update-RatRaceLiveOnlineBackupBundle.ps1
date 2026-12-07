param([Parameter(Mandatory=$true)][ValidatePattern('^[a-f0-9]{8}$')][string]$Release)
$ErrorActionPreference = 'Stop'
$root = 'G:\RatRace'
$backup = Join-Path $root 'backup-operations'
$releaseRoot = Join-Path $root "releases\$Release"
$bundle = Join-Path $backup "coordinated-$Release"
$runner = Join-Path $bundle 'deployment\windows\Run-RatRaceLiveBackup.ps1'
$modes = [ordered]@{RatRaceLiveBackup='Capture';RatRaceLiveBackupCheck='Check';RatRaceLiveRetentionPreview='Preview'}
$mutex = New-Object Threading.Mutex($false,'Global\RatRaceLiveMaintenance')
$locked = $false
$changed = @()
$prior = @{}
. (Join-Path $PSScriptRoot 'RatRaceProcessHelpers.ps1')
try {
    $locked = $mutex.WaitOne(0)
    if (!$locked) { throw 'Live deployment or backup already active.' }
    $inputs = & (Join-Path $PSScriptRoot 'Get-RatRaceOnlineBackupInputs.ps1') -Environment Live | ConvertFrom-Json
    if ($inputs.release_root -ne $releaseRoot -or (Test-Path -LiteralPath $bundle)) {
        throw 'Expected the coordinated live release and a new versioned backup bundle.'
    }
    $actions = @{}
    foreach ($name in $modes.Keys) {
        $task = Get-ScheduledTask -TaskName $name
        if (!$task.Settings.Enabled -or $task.State -eq 'Running' -or $task.Actions.Count -ne 1) {
            throw 'Expected an enabled idle live backup task with one action.'
        }
        $a = $task.Actions[0]
        $oldPath = [regex]::Match($a.Arguments,'(?i)(?:^|\s)-File\s+"([^"]+)"').Groups[1].Value
        $oldMode = $modes[$name]
        if (!(Test-RatRacePathScope $oldPath $backup) -or (Split-Path -Leaf $oldPath) -ne 'Run-RatRaceLiveBackup.ps1' -or
            $a.Arguments -notmatch "-Mode $oldMode\s*$") { throw 'Unexpected prior live backup action.' }
        $argsText = $a.Arguments.Replace('"'+$oldPath+'"','"'+$runner+'"')
        if ($oldMode -eq 'Capture') { $argsText = $argsText -replace '-Mode Capture\s*$','-Mode OnlineCapture' }
        $parameters = @{Execute=$a.Execute;Argument=$argsText}
        if ($a.WorkingDirectory) { $parameters.WorkingDirectory=$a.WorkingDirectory }
        $actions[$name] = New-ScheduledTaskAction @parameters
        $prior[$name] = $a
    }
    New-Item -ItemType Directory -Path $bundle | Out-Null
    & (Join-Path $PSScriptRoot 'Protect-RatRaceArtifact.ps1') -Path $bundle
    foreach ($directory in 'apps','deployment','scripts') {
        Copy-Item -LiteralPath (Join-Path $releaseRoot $directory) -Destination $bundle -Recurse
    }
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Run-RatRaceLiveBackup.ps1') -Destination $runner -Force
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'Run-RatRaceOnlineBackup.ps1') -Destination (Join-Path $bundle 'deployment\windows\Run-RatRaceOnlineBackup.ps1') -Force
    foreach ($name in $modes.Keys) {
        [IO.File]::WriteAllText((Join-Path $bundle "$name.rollback.xml"),(Export-ScheduledTask -TaskName $name))
        $changed += $name
        Set-ScheduledTask -TaskName $name -Action $actions[$name] | Out-Null
    }
    foreach ($name in $modes.Keys) {
        $info=Get-ScheduledTaskInfo -TaskName $name
        [pscustomobject]@{task=$name;next_utc=$info.NextRunTime.ToUniversalTime().ToString('o');bundle=$bundle}|ConvertTo-Json -Compress
    }
} catch {
    foreach ($name in $changed) { Set-ScheduledTask -TaskName $name -Action $prior[$name] | Out-Null }
    throw
} finally {
    if ($locked) { $mutex.ReleaseMutex() }
    $mutex.Dispose()
}
