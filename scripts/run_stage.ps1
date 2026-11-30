param([string]$Top='unit_test', [string[]]$Sources=@('rtl/cpu/rv32_pkg.sv','rtl/cpu/alu.sv','tb/tests/unit_test.sv'),
[string[]]$SimArgs=@(), [string]$LogName='', [switch]$FullSV, [switch]$SkipCompile, [string]$OutputDir='')
$ErrorActionPreference='Stop'
$python=if($env:SOC_PYTHON) { $env:SOC_PYTHON } else { (Get-Command python.exe -ErrorAction Stop).Source }
$root=Split-Path $PSScriptRoot -Parent
$out=if($OutputDir) { if([IO.Path]::IsPathRooted($OutputDir)) {$OutputDir} else {Join-Path $root $OutputDir} } else {Join-Path ([IO.Path]::GetTempPath()) ('soc-' + [guid]::NewGuid().ToString('N'))}
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONOPTIMIZE='0'
$argv=@((Join-Path $PSScriptRoot 'soc_runner.py'),'stage','--output-dir',$out,'--top',$Top)
if($LogName) { $argv += @('--log-name',$LogName) }
foreach($s in $Sources) { $argv += "--source=$s" }
foreach($s in $SimArgs) { $argv += "--sim-arg=$s" }
if($FullSV) { $argv += '--full-sv' }
if($SkipCompile) { $argv += '--skip-compile' }
& $python -B @argv
exit $LASTEXITCODE
