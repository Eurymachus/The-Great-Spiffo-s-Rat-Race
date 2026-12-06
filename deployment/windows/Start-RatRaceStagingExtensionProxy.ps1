param([Parameter(Mandatory=$true)][string]$NodeExecutable)
$ErrorActionPreference = 'Stop'
$expected = 'G:\RatRace_Staging\origin-proxy\extension'
if ($PSScriptRoot -ne $expected) { throw 'Unexpected extension bundle path.' }
$proxy = Join-Path $PSScriptRoot 'rat-race-origin.mjs'
$state = Join-Path $PSScriptRoot 'slot.txt'
foreach ($path in @($PSScriptRoot,$proxy,$state)) {
    if ((Get-Item -LiteralPath $path -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'Redirected staging extension path.'
    }
}
$node = (Resolve-Path -LiteralPath $NodeExecutable).Path
& $node $proxy serve $state 8009 8006 8008 1>> (Join-Path $PSScriptRoot 'proxy.log') 2>> (Join-Path $PSScriptRoot 'proxy.error.log')
exit $LASTEXITCODE
