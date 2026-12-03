function Test-RatRacePathScope {
    param(
        [Parameter(Mandatory = $true)][string]$Candidate,
        [Parameter(Mandatory = $true)][string]$InstallationRoot
    )

    $root = [IO.Path]::GetFullPath($InstallationRoot).TrimEnd('\')
    $path = [IO.Path]::GetFullPath($Candidate)
    return $path -eq $root -or $path.StartsWith(
        $root + "\", [StringComparison]::OrdinalIgnoreCase
    )
}

function Get-RatRaceWebTaskPort {
    param([Parameter(Mandatory = $true)][object]$Task)
    if ($Task.Actions.Count -ne 1 -or $Task.Actions[0].Arguments -notmatch '(?i)(?:^|\s)-Process\s+Web(?:\s|$)') {
        throw 'Expected one Rat Race web task action.'
    }
    $ports = [regex]::Matches($Task.Actions[0].Arguments, '(?i)(?:^|\s)-Port\s+([0-9]{1,5})(?=\s|$)')
    if ($ports.Count -ne 1 -or [int]$ports[0].Groups[1].Value -lt 1 -or [int]$ports[0].Groups[1].Value -gt 65535) {
        throw 'The web task needs one explicit valid port.'
    }
    [int]$ports[0].Groups[1].Value
}

function Get-RatRaceTaskPathArgument {
    param([object]$Task, [string]$Name, [string]$InstallationRoot)
    if ($Task.Actions.Count -ne 1) { throw 'Expected one Rat Race task action.' }
    $values = [regex]::Matches($Task.Actions[0].Arguments, '(?i)(?:^|\s)-' + [regex]::Escape($Name) + '\s+"([^"]+)"')
    if ($values.Count -ne 1 -or -not (Test-RatRacePathScope $values[0].Groups[1].Value $InstallationRoot)) {
        throw "Missing or out-of-scope Rat Race task argument $Name."
    }
    $values[0].Groups[1].Value
}

function Assert-RatRaceWorkerCompatibility {
    param([object]$WebTask, [object]$WorkerTask, [string]$InstallationRoot)
    $webEnv = @(Get-Content -LiteralPath (Get-RatRaceTaskPathArgument $WebTask EnvironmentFile $InstallationRoot))
    $workerEnv = @(Get-Content -LiteralPath (Get-RatRaceTaskPathArgument $WorkerTask EnvironmentFile $InstallationRoot))
    $web = Split-Path -Leaf (Get-RatRaceTaskPathArgument $WebTask ReleaseRoot $InstallationRoot)
    $worker = Split-Path -Leaf (Get-RatRaceTaskPathArgument $WorkerTask ReleaseRoot $InstallationRoot)
    if ($web -notmatch '^[a-f0-9]{7,40}$' -or $worker -notmatch '^[a-f0-9]{7,40}$' -or
        @($webEnv -match '^RELEASE_ID=').Count -ne 1 -or @($workerEnv -match '^RELEASE_ID=').Count -ne 1 -or
        "RELEASE_ID=$web" -cnotin $webEnv -or "RELEASE_ID=$worker" -cnotin $workerEnv) {
        throw 'Release roots and protected environment identities disagree.'
    }
    if ($web -ne $worker) {
        if (@($webEnv -match '^RATRACE_COMPATIBLE_WORKER_RELEASE=').Count -ne 1 -or
            "RATRACE_COMPATIBLE_WORKER_RELEASE=$worker" -cnotin $webEnv) {
            throw 'The web release does not explicitly accept the deployed worker release.'
        }
    }
    $skip = '^(RELEASE_ID|RATRACE_COMPATIBLE_WORKER_RELEASE)='
    if (Compare-Object @($webEnv -cnotmatch $skip) @($workerEnv -cnotmatch $skip) -SyncWindow 0 -CaseSensitive) {
        throw 'Protected web and worker environments disagree.'
    }
}

function Get-RatRaceActiveWebTask {
    param([string]$PrimaryTask, [string]$InstallationRoot)
    $primary = Get-ScheduledTask -TaskName $PrimaryTask
    $state = Join-Path $InstallationRoot 'origin-proxy\slot.txt'
    if (-not (Test-Path -LiteralPath $state)) { return $primary }
    if ((Get-Item -LiteralPath $state -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'Origin state must not be redirected.'
    }
    $port = (Get-Content -LiteralPath $state -Raw).Trim()
    if ($port -notmatch '^[0-9]{1,5}$') { throw 'No active web slot selected.' }
    if ((Get-RatRaceWebTaskPort $primary) -eq [int]$port) { return $primary }
    $alternate = Get-ScheduledTask -TaskName "$($PrimaryTask)Alternate"
    if ((Get-RatRaceWebTaskPort $alternate) -ne [int]$port) {
        throw 'Selected web slot does not match a Rat Race web task.'
    }
    return $alternate
}

function Get-RatRaceDeploymentProcessRoots {
    param(
        [Parameter(Mandatory = $true)][object[]]$Processes,
        [Parameter(Mandatory = $true)][string]$InstallationRoot,
        [string]$PythonExecutable = "",
        [ValidateSet("Web", "Worker", "Any")][string]$Process = "Any"
    )

    $installationPath = [IO.Path]::GetFullPath($InstallationRoot).TrimEnd('\')
    # Require a path token and a child-directory boundary, not a prefix sibling.
    $pathPattern = '(?:^|[\s"''])' + [regex]::Escape($installationPath + '\')
    $processPattern = if ($Process -eq "Any") {
        "-Process\s+(Web|Worker)(?:\s|$)"
    } else {
        "-Process\s+$Process(?:\s|$)"
    }
    $pythonPattern = if ($PythonExecutable) {
        '(?:^|[\s"''])' + [regex]::Escape([IO.Path]::GetFullPath($PythonExecutable)) + '(?=[\s"'']|$)'
    } else {
        "(?!)"
    }
    $runtimePattern = if ($Process -eq "Web") {
        "(-m\s+uvicorn\s+config\.asgi:application|manage\.py\s+run_hosted_web)"
    } elseif ($Process -eq "Worker") {
        "manage\.py\s+run_reference_update_worker"
    } else {
        "(-m\s+uvicorn\s+config\.asgi:application|manage\.py\s+(run_reference_update_worker|run_hosted_web))"
    }
    $matches = @($Processes | Where-Object {
        $commandLine = $_.CommandLine
        $launcherMatch = (
            $commandLine -and
            $commandLine -match $pathPattern -and
            $commandLine -match "Start-RatRace(Scheduled)?Process\.ps1" -and
            $commandLine -match $processPattern
        )
        $runtimeMatch = (
            $commandLine -and
            $commandLine -match $pythonPattern -and
            $commandLine -match $runtimePattern
        )
        $launcherMatch -or $runtimeMatch
    })
    $matchIds = @($matches | Select-Object -ExpandProperty ProcessId)
    @($matches | Where-Object { $matchIds -notcontains $_.ParentProcessId })
}

function Assert-RatRaceDeploymentStopped {
    param(
        [Parameter(Mandatory = $true)][object[]]$Processes,
        [Parameter(Mandatory = $true)][string]$InstallationRoot,
        [Parameter(Mandatory = $true)][string]$PythonExecutable
    )
    $activeRoots = @(Get-RatRaceDeploymentProcessRoots -Processes $Processes `
        -InstallationRoot $InstallationRoot -PythonExecutable $PythonExecutable -Process Any)
    if ($activeRoots.Count) {
        throw "Stop this deployment's web and worker tasks and process trees before preparing migrations. No preparation was performed."
    }
}

function Get-RatRaceProcessTreeIds {
    param(
        [Parameter(Mandatory = $true)][object[]]$Processes,
        [int[]]$RootProcessIds = @()
    )

    $selected = New-Object System.Collections.Generic.HashSet[int]
    function Add-Descendants {
        param([int]$ProcessId)
        foreach ($child in $Processes | Where-Object ParentProcessId -eq $ProcessId) {
            Add-Descendants -ProcessId ([int]$child.ProcessId)
        }
        [void]$selected.Add($ProcessId)
    }
    foreach ($processId in $RootProcessIds) {
        Add-Descendants -ProcessId $processId
    }
    @($selected)
}
