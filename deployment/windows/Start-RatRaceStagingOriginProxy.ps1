param([Parameter(Mandatory=$true)][string]$NodeExecutable)
$ErrorActionPreference = 'Stop'
$root = 'G:\RatRace_Staging\origin-proxy'
$proxy = Join-Path $root 'rat-race-origin.mjs'
$state = Join-Path $root 'slot.txt'
$node = (Resolve-Path -LiteralPath $NodeExecutable).Path
foreach ($path in @($root,$proxy,$state)) {
    if ((Get-Item -LiteralPath $path -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'Redirected staging origin path.'
    }
}
# Adopt supervision without disconnecting the already-routed bootstrap listener.
while ($listener = Get-NetTCPConnection -State Listen -LocalAddress '127.0.0.1' -LocalPort 8005 -ErrorAction SilentlyContinue) {
    $existing = Get-CimInstance Win32_Process -Filter "ProcessId=$($listener.OwningProcess)"
    if (-not $existing) {continue}
    if ($existing.ExecutablePath -ne $node -or
        $existing.CommandLine -notmatch [regex]::Escape($proxy) -or
        $existing.CommandLine -notmatch [regex]::Escape($state) -or
        $existing.CommandLine -notmatch '\bserve\b.*\b8005\s+8002\s+8006\s*$') {
        throw 'Unexpected staging proxy listener.'
    }
    Wait-Process -Id $existing.ProcessId -ErrorAction SilentlyContinue
}
& $node $proxy serve $state 8005 8002 8006
exit $LASTEXITCODE
