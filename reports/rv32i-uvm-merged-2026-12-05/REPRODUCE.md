# Reproduce the accepted merged-source scope

The following is the exact full-inventory command executed successfully on this host. Its 32-case executor bundle was separately executed and accepted at the same merged SoC revision. Choose fresh unused output paths for a new execution; the recorded paths already contain retained evidence.

```powershell
$env:TEMP = 'C:\rk-soc-261205-f9ff5b\tmp'
$env:TMP = $env:TEMP
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONOPTIMIZE = '0'
$env:GIT_OPTIONAL_LOCKS = '0'
$env:RV32_EXTERNAL_OBSERVER_SECONDS = '7800'
& 'C:\Users\CG\AppData\Local\Python\pythoncore-3.14-64\python.exe' '-B' 'C:\rk-soc-261205-f9ff5b\merged-soc\scripts\observe_execution.py' '--output' 'C:\rk-soc-261205-f9ff5b\inventory-merged' '--cwd' 'C:\rk-soc-261205-f9ff5b\merged-amba' '--budget' '7800' '--' 'C:\Users\CG\AppData\Local\Python\pythoncore-3.14-64\python.exe' '-B' 'C:\rk-soc-261205-f9ff5b\merged-amba\scripts\run_rv32_soc.py' '--soc-root' 'C:\rk-soc-261205-f9ff5b\merged-soc' '--output' 'C:\rk-soc-261205-f9ff5b\inventory-merged' '--qualification-json' 'C:\rk-soc-261205-f9ff5b\executor-merged\results.json' '--existing-output'
if ($LASTEXITCODE -ne 0) { throw 'Required SoC execution failed or was blocked' }
```

Required detached checkouts:
- `merged-amba`: https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification at `f41d9daf1d7e7260113c3709c7c83ebcdc77102a`.
- `merged-soc`: https://github.com/M-Roohan-Khan-28/RV32I-AXI4-Lite-SoC at `5fa85d0db3ec959defdf602d9c614fd145dfcb14`.

Set clone-local `core.autocrlf=false` before checkout and preserve exact Git bytes. The installed qualified Questa/UVM paths are recorded in source and command logs. This is not a claim of portability to unavailable simulators/licences.

For a new checkout, first run the actual existing executor prerequisite with a fresh output directory. The exact executed command is retained in [executor intent](raw/executor-merged-intent.json). It uses `scripts/observe_execution.py --budget 180 -- ... scripts/soc_runner.py qualification`; the downstream runner validates the full hash-linked 32-case bundle, Python identity and source revision. The five-group controller command is in [controller intent](raw/controller-merged-lock-intent.json), using the reviewed unchanged enclosure copied under [helpers](raw/helpers/run_bounded_command.py). It must pass before dependent HDL execution. No result may be reused merely because a summary says PASS.

The main command above invokes the existing 7800-second observer and complete, unfiltered 25-entry runner; it does not introduce another launcher framework. All per-command, persistence, cleanup, marker, fault and accounting checks remain enabled. Expected-negative children have nonzero exits where specified; their parents require exact intended diagnostics and process completion.
