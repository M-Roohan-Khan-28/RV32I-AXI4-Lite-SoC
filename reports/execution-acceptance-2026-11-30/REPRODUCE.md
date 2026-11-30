# Highest validated result: 31-case SoC execution qualification (NO HDL)

Use a clean detached LF checkout of SoC revision
`91c33f81f0f8817886a7618e25b2260efb01e540`, the recorded Python 3.14.3
executable and a fresh task-owned output. The actual tested command was:

```powershell
$env:TEMP='D:\rk-soc-261130-9d6c42\acceptance-261130-d92f6a\tmp'
$env:TMP=$env:TEMP
$env:PYTHONDONTWRITEBYTECODE='1'
$env:PYTHONOPTIMIZE='0'
& 'C:\Users\CG\AppData\Local\Python\pythoncore-3.14-64\python.exe' -B 'D:\rk-soc-261130-9d6c42\acceptance-261130-d92f6a\soc-locked\scripts\observe_execution.py' --output 'D:\rk-soc-261130-9d6c42\acceptance-261130-d92f6a\qualification-01' --cwd 'D:\rk-soc-261130-9d6c42\acceptance-261130-d92f6a\soc-locked' --budget 180 -- 'C:\Users\CG\AppData\Local\Python\pythoncore-3.14-64\python.exe' -B 'D:\rk-soc-261130-9d6c42\acceptance-261130-d92f6a\soc-locked\scripts\soc_runner.py' qualification --output-dir 'D:\rk-soc-261130-9d6c42\acceptance-261130-d92f6a\qualification-01' --existing-output
if ($LASTEXITCODE -ne 0) { throw 'Qualification or observed finalization failed' }
```

This historical output is now occupied. For reproduction change both output
arguments to the same new unused path, preserving old evidence. Do not use this
command to retry the failed AMBA prerequisite control or to authorize HDL.
The source checkout and inputs are recorded in PREFLIGHT.json; qualification
results record full revision, Python version/binary hash and raw script hashes.
