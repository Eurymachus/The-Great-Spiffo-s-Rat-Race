param([switch]$FirstRun)
$ErrorActionPreference = 'Stop'
$root = 'G:\RatRace\backup-operations'
$runner = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot 'Run-RatRaceLiveBackup.ps1')).Path
if (!$runner.StartsWith($root + '\', [StringComparison]::OrdinalIgnoreCase)) { throw 'Install from the protected live bundle.' }
if (![Diagnostics.EventLog]::SourceExists('RatRaceLiveMaintenance')) {
    New-EventLog -LogName Application -Source 'RatRaceLiveMaintenance'
}
$principal = New-ScheduledTaskPrincipal -UserId SYSTEM -LogonType ServiceAccount -RunLevel Highest
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -MultipleInstances IgnoreNew -ExecutionTimeLimit ([timespan]::Zero)
$now = Get-Date
$firstCheck = $now.Date.AddHours($now.Hour).AddMinutes(35)
if ($firstCheck -lt $now.AddMinutes(10)) { $firstCheck = $firstCheck.AddHours(1) }
$specifications = @(
    @{Name='RatRaceLiveBackup';Mode='Capture';Trigger=(New-ScheduledTaskTrigger -Daily -At '04:20');Offset=1},
    @{Name='RatRaceLiveBackupCheck';Mode='Check';Trigger=(New-ScheduledTaskTrigger -Once -At $firstCheck -RepetitionInterval (New-TimeSpan -Hours 1));Offset=4},
    @{Name='RatRaceLiveRetentionPreview';Mode='Preview';Trigger=(New-ScheduledTaskTrigger -Daily -At '05:20');Offset=5}
)
foreach ($entry in $specifications) {
    if (Get-ScheduledTask -TaskName $entry.Name -ErrorAction SilentlyContinue) { throw "Task already exists: $($entry.Name)" }
}
foreach ($entry in $specifications) {
    $triggers = @($entry.Trigger)
    if ($FirstRun) { $triggers += New-ScheduledTaskTrigger -Once -At $now.AddMinutes($entry.Offset) }
    $action = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$runner`" -Mode $($entry.Mode)"
    Register-ScheduledTask -TaskName $entry.Name -Action $action -Trigger $triggers -Principal $principal -Settings $settings -Description 'Live Rat Race local backup maintenance. Retention preview only.' | Out-Null
}
