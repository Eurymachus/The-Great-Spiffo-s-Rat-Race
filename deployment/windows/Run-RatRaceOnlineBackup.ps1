param([Parameter(Mandatory=$true)][ValidateSet('Staging','Live')][string]$Environment)
$ErrorActionPreference = 'Stop'
$root = if ($Environment -eq 'Staging') {'G:\RatRace_Staging'} else {'G:\RatRace'}
. (Join-Path $PSScriptRoot 'RatRaceProcessHelpers.ps1')
$layout = if ($Environment -eq 'Staging') { Get-RatRaceStagingIngressLayout $root } else { Get-RatRaceLiveIngressProxy $root }
$active = Get-RatRaceLayoutWebTask $layout
$python = Get-RatRaceTaskPathArgument $active PythonExecutable $root
$tool = Join-Path $PSScriptRoot '..\..\scripts\capture_isolated_online_backup.py'
& $python -B $tool --hosted $Environment.ToLowerInvariant()
if ($LASTEXITCODE -ne 0) { throw 'Coordinated backup failed. No maintenance fallback was attempted.' }
