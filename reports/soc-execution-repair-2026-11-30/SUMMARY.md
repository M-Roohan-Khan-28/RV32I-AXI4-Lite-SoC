# SoC execution repair: prerequisite and portable baseline PASS

Tested candidate: `9bcad21cd10b8e2edc2d721a881f927645f7dcbb`.
DUT/bench/program base: `dd574d8fa19810db110844d8f79b3862a7a93190`.
The existing 57 DUT/bench/program files are unchanged, and all 72 execution files
in the final detached checkout match their Git blob bytes exactly (LF policy).

- Runner qualification: **16 PASS, 0 FAIL, 0 NOT RUN**, worker/outer exits 0.
- Focused original unit_test: PASS, worker/outer exits 0.
- Fresh detached baseline: **24/24 functional variants PASS**; separate checker
  **1 legal accepted, 8 expected-negative detections**, checker/worker/outer exits 0.
- All required owned-process completion observations confirmed; no unresolved identities.
- Actual simulator: `Model Technology ModelSim - INTEL FPGA STARTER EDITION vsim 2020.1 Simulator 2020.02 Feb 28 2020`.
- Existing deterministic functional seeds: 1, 17, 2026. Checker controls are directed.
- UVM/SVA advanced SoC implementation is a subsequent eligible phase, not established
  by these portable results. Coverage/randomization/original advanced ALU/APB NOT RUN.

## Preserved failures and corrections

Candidate `4f966ca0b57739389cf5d4ba635791db035dc278`: qualification-01
13 PASS / 1 FAIL / 1 NOT RUN, worker/outer exits 1. The checker resolver ignored
an absent explicit MODELSIM_BIN and fell back to PATH. This accidentally launched
checker HDL during a no-HDL preflight control; its incomplete results are NOT a
baseline qualification. The control reached its 30-second limit (native exit 124),
with cleanup confirmed. A FINALIZATION_UNCONFIRMED message is preserved in its
worker log, not treated as success. The resolver correction at
`ae963704f07a88b41696ff349a55de39955ced3d` made the explicit path authoritative;
targeted-02 passed 1/1, outer 0.

That candidate's complete qualification-02 again recorded 13 PASS / 1 FAIL /
1 NOT RUN, worker/outer 1. git-head hit ROOT_EXIT_WITH_ACTIVE_DESCENDANT because
the first job snapshot was taken before the separate root wait. Snapshot and
wait observations were incorrectly treated as atomic. Cleanup completed; the
recorded Git root exit was 0. Corrected source waits for full completion only
until the original command deadline, never resetting or increasing it. Targeted
short-descendant, long-descendant and checker-preflight controls each passed.
The added short-descendant native control makes the final inventory 16 cases.

The original failures remain unchanged. No ALU campaign, tracing or optimizer
investigation ran. The synthetic unconfirmed-completion decision control is
explicitly separate from actual native timeout/descendant cleanup controls.

## Reproduce the tested baseline (fresh task-owned USB paths)

The prerequisite command was executed separately before the focused and full
baseline. Stop on any failure. Check out this exact candidate with
`core.autocrlf=false`; set TEMP/TMP to an existing task-owned USB temporary path.

```powershell
$env:SOC_PYTHON = 'C:\Users\CG\AppData\Local\Python\pythoncore-3.14-64\python.exe'
$env:MODELSIM_BIN = 'C:\intelFPGA\20.1\modelsim_ase\win32aloem'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONOPTIMIZE = '0'
& $env:SOC_PYTHON -B scripts/qualify_soc_exec.py --output-dir <fresh-qualification-output>
if ($LASTEXITCODE -ne 0) { throw 'Execution prerequisite failed' }
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/run_regression.ps1 -OutputDir <fresh-baseline-output>
if ($LASTEXITCODE -ne 0) { throw 'Required baseline failed' }
```

Exact executed output paths/argv/cwd, native exit and ownership observations are
in each command receipt. `records/*-launch.json` records the caller-observed exit.
`MANIFEST.json` hashes the captured report/log bytes; scoped Git attributes disable
newline conversion for this report. Compilation products remain private on USB.
No full ISA/protocol compliance, coverage closure, synthesis, timing, FPGA or
hardware result is claimed. Previous releases and source locks are untouched.
