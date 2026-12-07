function Test-RatRaceBackupCheckContention {
    param([string]$CaptureTask, [string]$StateRoot, [string]$PackageRoot)
    $now = [DateTime]::UtcNow
    $task = Get-ScheduledTask -TaskName $CaptureTask -ErrorAction Stop
    $info = Get-ScheduledTaskInfo -TaskName $CaptureTask -ErrorAction Stop
    $started = $info.LastRunTime.ToUniversalTime()
    if (!$task.Settings.Enabled -or $task.State -ne 'Running' -or
        $started -gt $now -or $started -le $now.AddHours(-1)) { return $false }
    $capture = Get-Content -LiteralPath (Join-Path $StateRoot 'capture-status.json') -Raw | ConvertFrom-Json
    $check = Get-Content -LiteralPath (Join-Path $StateRoot 'check-status.json') -Raw | ConvertFrom-Json
    if ($capture.state -notin @('success','running') -or $check.state -ne 'success') { return $false }
    $name = $check.detail.package
    if ($name -notmatch '^backup-(?<start>\d{8}T\d{6}Z)-[a-f0-9]+$') { return $false }
    $packageStart = [DateTimeOffset]::ParseExact(
        $Matches.start, "yyyyMMdd'T'HHmmss'Z'", [Globalization.CultureInfo]::InvariantCulture,
        [Globalization.DateTimeStyles]::AssumeUniversal
    ).UtcDateTime
    # Package start is a conservative lower bound on manifest completion.
    return ($packageStart -le $now -and $packageStart -gt $now.AddHours(-30) -and
        (Test-Path -LiteralPath (Join-Path $PackageRoot "$name\artifact.json") -PathType Leaf))
}
