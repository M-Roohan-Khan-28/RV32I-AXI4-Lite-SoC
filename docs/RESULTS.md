## Completed bounded deterministic UVM/SVA milestone - 5 December 2026

[Fresh merged-source evidence](../reports/rv32i-uvm-merged-2026-12-05/SUMMARY.md) records **25/25 required PASS**, actual worker/controller/observer exits **0/0/0**, from detached AMBA `f41d9daf1d7e7260113c3709c7c83ebcdc77102a` and SoC `5fa85d0db3ec959defdf602d9c614fd145dfcb14`. The exact merged executor passed 32/32, controller qualification 5/5; inventory includes 16 functional scenarios, 1 legal/11 negative assertion controls, seven intended fault detections, and the portable 24-run plus 1/8 checker baseline. [Executed command](../reports/rv32i-uvm-merged-2026-12-05/REPRODUCE.md), raw logs, input hashes and measured waveforms are published separately. Coverage, randomization and original advanced ALU/APB remain NOT RUN; full ISA/AXI compliance and physical implementation remain unverified. Historical failures remain valid; no storage root cause or general repeatability is claimed. Earlier status sections below are historical.

---

## Current bounded deterministic UVM/SVA milestone ? candidate accepted

[Actual internal-drive execution and raw evidence](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/cdb8fae2d85e5177b8ba8cce999195aeeadbdd4f/reports/rv32i-internal-drive-2026-12-05/SUMMARY.md) records 25/25 required PASS, including 16 functional cases, 1 legal/11 negative assertion controls, seven independently detected faults, and the portable baseline of 24 runs plus 1 legal/8 negative checker cases. Executor qualification passed 32/32 and controller qualification 5/5; worker/controller/observer exits were 0. The exact tested SoC source is `4c50d2236e4a38057d9145457f3bb2c1a81ee1d5`; later changes in this PR are documentation/evidence only. Historical failures remain preserved. Merged-source execution is pending; no storage root cause or general repeatability is claimed. Coverage, randomization and original advanced ALU/APB remain NOT RUN; complete ISA/AXI compliance and physical implementation remain unverified. Earlier status sections below are historical.

---

# Measured verification results

## Additional transaction-varying latency regression — 6 November 2026

The published [PR #2](https://github.com/M-Roohan-Khan-28/RV32I-AXI4-Lite-SoC/pull/2) merged normally at `9d44abcd5f9647ee59b85306baf828d195cb704c`. A fresh GitHub clone of that `main` commit ran `powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/run_regression.ps1` with `MODELSIM_BIN=C:\intelFPGA\20.1\modelsim_ase\win32aloem`. The wrapper exited **0** and reported **24/24 PASS**. The three varying-latency seeds again produced 234 retirements each, with wait counts 167, 150 and 152. [Clean-main console and selected raw logs](../reports/clean-main-2026-11-06/) are separate from the historical `logs/` and earlier branch evidence. This evidence-only commit follows the tested merged source; it changes no RTL, testbench, script or earlier log.

Source revision `14fb8e6a854308aa45c16ab19e44ee3040edb2ea` was compiled
and run in an isolated test clone with ModelSim Intel FPGA Starter Edition
`vsim 2020.1 Simulator 2020.02 Feb 28 2020`:

```powershell
$env:MODELSIM_BIN='C:\intelFPGA\20.1\modelsim_ase\win32aloem'
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/run_regression.ps1
```

The extended regression passed **24/24 runs**, wrapper exit **0**, compile
0 errors/0 warnings. The three added tests use deterministic delay seeds
1, 17 and 2026. Each executes the existing full instruction program against
the independent architectural model, checks the register file after every
retirement and compares initialized SRAM words at completion. All three
retired 234 instructions, observed four writes and five reads, and verified
that accepted AW and AR transactions had different stall lengths:

| Seed | CPU wait cycles | AW stall range | AR stall range |
| ---: | ---: | ---: | ---: |
| 1 | 167 | 6–10 | 3–11 |
| 17 | 150 | 2–11 | 2–9 |
| 2026 | 152 | 1–11 | 2–7 |

Fresh summary, compile and 24 simulation logs are retained under
`reports/varying-latency-2026-11-06/`, separate from the historical `logs/`.
In an isolated disposable commit
`f3a3ce58b9140ca8c11a9610621d3fa2bf038b02`, the verification-only
delay function was forced to one cycle. The new checker reported
`Fatal: memory latency did not vary seed=1 AW=1..1 AR=1..1` and one simulator
error; `scripts/run_stage.ps1` exited **1** after inspecting that log.
The published source branch contains no such fault.
The original 21 runs and their old evidence remain identified below. These
new runs do not establish full ISA compliance or licensed coverage.

Environment: Windows, ModelSim Intel FPGA Starter Edition **2020.1**, simulator build dated 2020-02-28. Verification run date: **2026-09-13**. Commands and timestamps are retained in the logs. No external dependencies or RISC-V compiler were installed.

## Portable regression

**21 / 21 runs passed.** The final portable compilation reports zero errors and zero warnings. All runs elaborate and simulate; the launcher rejects missing PASS markers and simulation failures. See [regression summary](../logs/regression_summary.log) and [complete transcript](../logs/regression_console.log).

| Check | Observed result | Evidence |
|---|---|---|
| ALU | Ten operation vectors pass | `logs/unit_test.log` |
| Register file | All 32 registers, ignored x0 writes, write-disable and reset pass | `logs/register_file_test.log` |
| Immediate/decoder/control | Signed immediate extremes and branch/control checks pass | `logs/decode_test.log`, `logs/control_test.log` |
| Standalone CPU | Arithmetic, taken branch and jump pass | `logs/cpu_test.log` |
| SRAM | 20 checks; all 16 WSTRB masks, boundaries and retention pass | `logs/sram_test.log` |
| AXI slave | 58 checked accesses pass | `logs/axi_slave_test.log` |
| AXI master | 26 accesses per run; all three AW/W orders pass | `logs/axi_master_test.log`, `logs/master_address_first.log`, `logs/master_together.log` |
| AXI reset/arbitration | Partial AW/W, stalled B/R reset, concurrent read/write and depth-3 bounds pass | `logs/axi_reset_test.log` |
| SoC integration | x3=30; SRAM at 0x10000000=30; x5=30; exactly one write and one read | `logs/soc_integration_test.log` |
| Integration wait | Nine waiting cycles; PC holds; no early retirement | `logs/soc_integration_test.log` |
| Full instruction program | 235 instructions retired and compared | `logs/cpu_isa_test.log` |
| Delayed full program | 235 retirements, 189 wait cycles, four stores and five loads | `logs/delayed_core_test.log` |
| CPU fault paths | Ten scenarios pass | `logs/fault_test.log` |
| Separate program tests | Arithmetic 190, branch 31, load/store 16 retirements | `logs/cpu_arithmetic.log`, `logs/cpu_branch.log`, `logs/cpu_load_store.log` |
| Layered AXI scoreboard | 1586 checks/seed, zero failures; seeds 1,17,2026 | `logs/tb_top.log`, `logs/oop_seed_17.log`, `logs/oop_seed_2026.log` |

The three OOP seeds total **4758 checked transactions**, comprising 3936 writes and 822 reads. These counts exclude the separate directed bus and CPU tests.

## Observed functional bins

These are measured portable counters, **not simulator covergroup or code-coverage percentages**. [Raw coverage summaries](../logs/coverage_summary.log) preserve the simulator output.

| Category | Hit / target | Raw representation |
|---|---|---|
| Required CPU instructions | 31 / 31 | `instruction_mask=7fffffff` |
| Branch taken/untaken combinations | 12 / 12 | `branch_outcomes=fff` |
| AXI read/write kinds | 2 / 2 | 274 reads and 1312 writes per OOP seed |
| WSTRB patterns | 16 / 16 | `strobes=ffff` |
| SRAM address quarters | 4 / 4 | `regions=1111` |
| AW before W / same cycle / W before AW | 3 / 3 | `AW/W_orders=111` |
| Channels observed under backpressure | 5 / 5 | `delayed_channels=11111` in AW,W,B,AR,R bit order |
| Read-after-write | 272 hits/seed | `RAW=272` |
| Repeated writes | 16 hits/seed | `repeated_writes=16` |

## Full SystemVerilog feature status

`vlog -sv +define+FULL_SV -f scripts/filelist.f` compiles the final SVA, constrained-random and covergroup sources with **zero errors**. Three warnings identify assertion features requiring Questa. See `logs/full_sv_compile.log`.

An explicit runtime capability probe failed at elaboration because this installed edition lacks the verification license:

```text
Unable to checkout verification license - testbench generation feature
(randomize, randcase, randsequence, covergroup) is only supported with QuestaSim.
```

See `logs/full_sv_capability.log`. This is a tool/license limitation, not a passing test and not omitted from the report. **Concurrent SVA execution, solver-based constrained randomization, licensed covergroup percentages, UCDB generation and Xcelium execution have not been verified here.** The functional tests use the portable class environment and procedural assertion equivalents. SVA/covergroups remain in the delivered sources for a licensed Questa/Xcelium run.

## Artifacts and remaining limits

`logs/integration.vcd` is an actual generated waveform; the readable integration trace contains the full fetch/store/load/writeback sequence. All requested RTL, verification files, HEX programs, simulation scripts and design/verification documents are present. There are no placeholder RTL modules.

No synthesis, area report, timing analysis, physical SRAM macro integration, FPGA programming, formal proof or official RISC-V compliance suite was run. The implemented ISA is the requested 31-instruction subset; exclusions are listed in README. Icarus and Verilator were unavailable. The licensed runtime verification items above remain the only simulator-specific verification gap; they must not be represented as completed coverage closure.
# Required response-order qualification — 8 November 2026

A [clean detached branch clone](../reports/technical-release-2026-11-08/SUMMARY.md)
at `6af4cd8e5b49d592610281d6bd953114128b6762` passed 24/24 functional
runs and, as a required separate substep, one legal response-order checker
case plus eight individually expected negative detections. The project wrapper
exited 0. Raw logs and JSON retain actual simulator and source revisions.
The qualification detections are not counted as additional SoC functional
runs or complete protocol coverage.

## SoC execution repair and subsequent advanced gate

[Runner evidence](../reports/soc-execution-repair-2026-11-30/SUMMARY.md) tests source
`9bcad21cd10b8e2edc2d721a881f927645f7dcbb` with ModelSim 2020.1. The named
16-control runner inventory passed; the focused unit test and fresh detached
24-functional plus 1-legal/8-negative checker baseline passed. Every aggregate
worker/outer exit was 0; owned process completion was confirmed. Raw failures
before two source corrections remain separate. Generated libraries live in
fresh output/build paths, not the frozen checkout. See the
[execution contract](EXECUTION_CONTRACT.md) for limits and reproduction prerequisites.

The follow-on AMBA candidate `436d6cad3ba80100ead457e0ef57abc0061d8193` compiled
and ran two real UVM/SVA capability controls under Questa 2025.2, but failed
its five-second final-report acknowledgement requirement. The accepted gate
status is FAIL (worker/outer 1), even though raw provisional results.json lists
two simulation PASS records. [Preserved failed gate](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/a2e7a5bfcdca795474bb282fc5af36d4aa1fae4b/reports/rv32i-capability-2026-11-30/SUMMARY.md).
The source of the finalization delay is unresolved; no unchanged retry or
broader investigation was performed. Dependent advanced environment, faults,
waveforms and final validation remain NOT RUN. No full ISA/protocol compliance
or coverage/physical-implementation result is implied.

A subsequent reporting-only correction distinguishes an attempted checker command
from a suppressed command. Offline replay of three existing records passed:
failed case-5 is now FAIL with only cases 6-8 NOT RUN. Raw historical JSON is
unchanged. See [accounting review](../reports/soc-execution-repair-2026-11-30/ACCOUNTING_REVIEW.json).
The executable baseline remains tested at 9bcad21cd10b8e2edc2d721a881f927645f7dcbb;
no process or HDL rerun of the later reporting correction is claimed.
