param([Parameter(Mandatory=$true)][ValidateSet('Staging','Live')][string]$Environment)
$ErrorActionPreference = 'Stop'
$root = if ($Environment -eq 'Staging') {'G:\RatRace_Staging'} else {'G:\RatRace'}
$python = Join-Path $root 'venv\Scripts\python.exe'
$tool = Join-Path $PSScriptRoot '..\..\scripts\capture_isolated_online_backup.py'
& $python -B $tool --hosted $Environment.ToLowerInvariant()
if ($LASTEXITCODE -ne 0) { throw 'Coordinated backup failed. No maintenance fallback was attempted.' }
