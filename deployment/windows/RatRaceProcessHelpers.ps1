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

function Resolve-RatRaceLiveProxyPort {
    param([object[]]$Ingress)
    $ports = @(foreach ($hostname in 'tgsrr.com','www.tgsrr.com') {
        $routes = @($Ingress | Where-Object hostname -eq $hostname)
        if ($routes.Count -ne 1 -or $routes[0].service -notmatch '^http://127\.0\.0\.1:(8010|8012|8013)$') {
            throw "Unverified live origin for $hostname."
        }
        [int]$Matches[1]
    })
    if ($ports[0] -ne $ports[1]) { throw 'Live routes point to different proxies. Finish or revert the ingress switch first.' }
    $ports[0]
}

function Get-RatRaceLiveLayout {
    param([string]$InstallationRoot, [ValidateSet(8010,8012,8013)][int]$Port)
    $root = Join-Path $InstallationRoot 'origin-proxy'
    $scriptPath, $taskName = switch ($Port) {
        8010 { 'rat-race-origin.mjs'; 'RatRaceOriginProxy' }
        8012 { 'maintenance-page-preview-candidate\rat-race-origin.mjs'; 'RatRaceOriginProxyParallel' }
        8013 { 'extension\rat-race-origin.mjs'; 'RatRaceOriginProxyExtension' }
    }
    $slots = if ($Port -eq 8013) { @(8000,8014) } else { @(8000,8011) }
    $webTasks = if ($Port -eq 8013) { @('RatRaceWeb','RatRaceWebExtension') } else { @('RatRaceWeb','RatRaceWebAlternate') }
    $statePath = if ($Port -eq 8013) { 'extension\slot.txt' } else { 'slot.txt' }
    [pscustomobject]@{
        Port=$Port; ProxyTask=$taskName; Script=(Join-Path $root $scriptPath)
        State=(Join-Path $root $statePath); Slots=$slots; WebTasks=$webTasks
    }
}

function Get-RatRaceLiveIngressProxy {
    param([string]$InstallationRoot)
    $receipt = @(& curl.exe --noproxy '*' --fail --silent --max-time 5 'http://127.0.0.1:20241/config')
    if ($LASTEXITCODE -or !$receipt) { throw 'Could not read the live connector routes.' }
    $tunnel = ($receipt -join "`n") | ConvertFrom-Json
    $config = if ($tunnel.config -is [string]) { $tunnel.config | ConvertFrom-Json } else { $tunnel.config }
    Test-RatRaceProxyLayout (Get-RatRaceLiveLayout $InstallationRoot (Resolve-RatRaceLiveProxyPort $config.ingress))
}

function Resolve-RatRaceStagingProxyPort {
    param([object[]]$Ingress)
    $routes = @($Ingress | Where-Object hostname -eq 'dev.tgsrr.com')
    if ($routes.Count -ne 1 -or $routes[0].service -notmatch '^http://127\.0\.0\.1:(8005|8007|8009)$') {
        throw 'Unverified staging origin for dev.tgsrr.com.'
    }
    [int]$Matches[1]
}

function Get-RatRaceStagingLayout {
    param([string]$InstallationRoot, [ValidateSet(8005,8007,8009)][int]$Port)
    $root = Join-Path $InstallationRoot 'origin-proxy'
    $scriptPath, $taskName = switch ($Port) {
        8005 { 'rat-race-origin.mjs'; 'RatRaceStagingOriginProxy' }
        8007 { 'drain-candidate-a12b2d84\rat-race-origin.mjs'; 'RatRaceStagingOriginProxyParallel' }
        8009 { 'extension\rat-race-origin.mjs'; 'RatRaceStagingOriginProxyExtension' }
    }
    $slots = if ($Port -eq 8009) { @(8006,8008) } else { @(8002,8006) }
    $webTasks = if ($Port -eq 8009) { @('RatRaceStagingWebAlternate','RatRaceStagingWebExtension') }
                else { @('RatRaceStagingWeb','RatRaceStagingWebAlternate') }
    $statePath = if ($Port -eq 8009) { 'extension\slot.txt' } else { 'slot.txt' }
    [pscustomobject]@{
        Port=$Port; ProxyTask=$taskName; Script=(Join-Path $root $scriptPath)
        State=(Join-Path $root $statePath); Slots=$slots; WebTasks=$webTasks
    }
}

function Get-RatRaceStagingIngressLayout {
    param([string]$InstallationRoot)
    $response = Invoke-RestMethod 'http://127.0.0.1:20241/config' -TimeoutSec 5
    $config = if ($response.config -is [string]) { $response.config | ConvertFrom-Json } else { $response.config }
    Test-RatRaceProxyLayout (Get-RatRaceStagingLayout $InstallationRoot (Resolve-RatRaceStagingProxyPort $config.ingress))
}

function Test-RatRaceProxyLayout {
    param([object]$Layout)
    $task = Get-ScheduledTask -TaskName $layout.ProxyTask
    $listener = @(Get-NetTCPConnection -LocalAddress '127.0.0.1' -LocalPort $layout.Port -State Listen)
    if ($task.State -ne 'Running' -or !$task.Settings.Enabled -or $task.Principal.UserId -ne 'SYSTEM' -or
        $task.Actions.Count -ne 1 -or $listener.Count -ne 1) {
        throw 'Origin proxy task or listener is ambiguous.'
    }
    $process = Get-CimInstance Win32_Process -Filter "ProcessId=$($listener[0].OwningProcess)"
    $slots = $layout.Slots -join '\s+'
    if (!$process -or $process.ExecutablePath -notlike '*\node.exe' -or
        ($layout.Port -in 8010,8012 -and $process.ExecutablePath -ne $task.Actions[0].Execute) -or
        $process.CommandLine -notmatch [regex]::Escape($layout.Script) -or
        $process.CommandLine -notmatch [regex]::Escape($layout.State) -or
        $process.CommandLine -notmatch "\bserve\b.*\b$($layout.Port)\s+$slots\s*$") {
        throw 'Unexpected origin proxy process.'
    }
    if ($layout.Port -eq 8013) {
        $launcher = Join-Path (Split-Path -Parent $layout.Script) 'Start-RatRaceExtensionProxy.ps1'
        $parent = Get-CimInstance Win32_Process -Filter "ProcessId=$($process.ParentProcessId)"
        if (!$parent -or $parent.CreationDate -gt $process.CreationDate -or
            $parent.CommandLine -notmatch [regex]::Escape($launcher) -or
            $task.Actions[0].Arguments -notmatch [regex]::Escape($launcher) -or
            $task.Actions[0].Arguments -notmatch [regex]::Escape($process.ExecutablePath)) {
            throw 'Live extension listener is not owned by the expected supervised launcher.'
        }
    }
    $layout | Add-Member -NotePropertyName Node -NotePropertyValue $process.ExecutablePath -Force -PassThru
}

function Get-RatRaceStagingWebTask {
    param([object]$Layout)
    Get-RatRaceLayoutWebTask $Layout
}

function Get-RatRaceLayoutWebTask {
    param([object]$Layout)
    if ((Get-Item -LiteralPath $Layout.State -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'Origin state must not be redirected.'
    }
    $selected = (Get-Content -LiteralPath $Layout.State -Raw).Trim()
    if ($selected -notmatch '^\d{4}$') { throw 'No web slot selected.' }
    $index = [Array]::IndexOf($Layout.Slots, [int]$selected)
    if ($index -lt 0) { throw 'Selected staging web port is outside the active layout.' }
    $task = Get-ScheduledTask -TaskName $Layout.WebTasks[$index]
    if ((Get-RatRaceWebTaskPort $task) -ne [int]$selected) {
        throw 'Selected web port does not match its scheduled task.'
    }
    $task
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
