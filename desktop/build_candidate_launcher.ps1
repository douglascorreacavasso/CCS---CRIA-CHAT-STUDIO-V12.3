param([string]$Output = (Join-Path (Split-Path $PSScriptRoot -Parent) 'Cria Chat Studio - R41.exe'))
$ErrorActionPreference='Stop'
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$icon = Join-Path (Split-Path $PSScriptRoot -Parent) 'assets\icon.ico'
& $csc /nologo /target:winexe /optimize+ "/out:$Output" "/win32icon:$icon" /reference:System.Windows.Forms.dll (Join-Path $PSScriptRoot 'CandidateLauncher.cs')
if($LASTEXITCODE -ne 0){throw "Falha no build: $LASTEXITCODE"}
