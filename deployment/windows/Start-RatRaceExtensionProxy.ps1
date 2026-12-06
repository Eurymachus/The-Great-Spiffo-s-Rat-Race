param(
    [Parameter(Mandatory=$true)][ValidateSet('Staging','Live')][string]$Environment,
    [Parameter(Mandatory=$true)][string]$NodeExecutable
)
$ErrorActionPreference = 'Stop'
$staging = $Environment -eq 'Staging'
$expected = if ($staging) { 'G:\RatRace_Staging\origin-proxy\extension' } else { 'G:\RatRace\origin-proxy\extension' }
$ports = if ($staging) { @(8009,8006,8008) } else { @(8013,8000,8014) }
if ($PSScriptRoot -ne $expected) { throw 'Unexpected extension bundle path.' }
$proxy = Join-Path $PSScriptRoot 'rat-race-origin.mjs'
$state = Join-Path $PSScriptRoot 'slot.txt'
foreach ($path in @($PSScriptRoot,$proxy,$state)) {
    if ((Get-Item -LiteralPath $path -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'Redirected extension path.'
    }
}
$node = (Resolve-Path -LiteralPath $NodeExecutable).Path
& $node $proxy serve $state @ports 1>> (Join-Path $PSScriptRoot 'proxy.log') 2>> (Join-Path $PSScriptRoot 'proxy.error.log')
exit $LASTEXITCODE
