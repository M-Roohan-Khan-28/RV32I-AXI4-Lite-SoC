param([switch]$FullSV, [string]$OutputDir='')
$ErrorActionPreference='Stop'
$python=if($env:SOC_PYTHON) { $env:SOC_PYTHON } else { (Get-Command python.exe -ErrorAction Stop).Source }
$root=Split-Path $PSScriptRoot -Parent
$out=if($OutputDir) { if([IO.Path]::IsPathRooted($OutputDir)) {$OutputDir} else {Join-Path $root $OutputDir} } else {Join-Path ([IO.Path]::GetTempPath()) ('soc-' + [guid]::NewGuid().ToString('N'))}
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONOPTIMIZE='0'
$argv=@((Join-Path $PSScriptRoot 'soc_runner.py'),'regression','--output-dir',$out)
if($FullSV) { $argv += '--full-sv' }
& $python -B @argv
exit $LASTEXITCODE
