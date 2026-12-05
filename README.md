## Completed bounded deterministic UVM/SVA milestone - 5 December 2026

[Fresh merged-source evidence](reports/rv32i-uvm-merged-2026-12-05/SUMMARY.md) records **25/25 required PASS**, actual worker/controller/observer exits **0/0/0**, from detached AMBA `f41d9daf1d7e7260113c3709c7c83ebcdc77102a` and SoC `5fa85d0db3ec959defdf602d9c614fd145dfcb14`. The exact merged executor passed 32/32, controller qualification 5/5; inventory includes 16 functional scenarios, 1 legal/11 negative assertion controls, seven intended fault detections, and the portable 24-run plus 1/8 checker baseline. [Executed command](reports/rv32i-uvm-merged-2026-12-05/REPRODUCE.md), raw logs, input hashes and measured waveforms are published separately. Coverage, randomization and original advanced ALU/APB remain NOT RUN; full ISA/AXI compliance and physical implementation remain unverified. Historical failures remain valid; no storage root cause or general repeatability is claimed. Earlier status sections below are historical.

---

## Current bounded deterministic UVM/SVA milestone ? candidate accepted

[Actual internal-drive execution and raw evidence](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/cdb8fae2d85e5177b8ba8cce999195aeeadbdd4f/reports/rv32i-internal-drive-2026-12-05/SUMMARY.md) records 25/25 required PASS, including 16 functional cases, 1 legal/11 negative assertion controls, seven independently detected faults, and the portable baseline of 24 runs plus 1 legal/8 negative checker cases. Executor qualification passed 32/32 and controller qualification 5/5; worker/controller/observer exits were 0. The exact tested SoC source is `4c50d2236e4a38057d9145457f3bb2c1a81ee1d5`; later changes in this PR are documentation/evidence only. Historical failures remain preserved. Merged-source execution is pending; no storage root cause or general repeatability is claimed. Coverage, randomization and original advanced ALU/APB remain NOT RUN; complete ISA/AXI compliance and physical implementation remain unverified. Earlier status sections below are historical.

---

# RV32I-Subset SoC with AXI4-Lite SRAM

**SystemVerilog · 31-instruction RV32I subset · RTL and verification**

A non-pipelined 32-bit processor implementing a 31-instruction RV32I subset, integrated with an AXI4-Lite data path and SRAM. The repository includes unit tests, instruction-reference checks, and SoC integration tests. The introductory integration program adds 10 and 20, stores 30 through AXI4-Lite, and reads it back into a CPU register.

[Architecture](docs/ARCHITECTURE.md) · [Verification plan](docs/VERIFICATION_PLAN.md) · [Recorded results](docs/RESULTS.md) · [Waveforms](waves/README.md)

The publishing copy passed **21/21 portable regression runs** with ModelSim Intel
FPGA Starter Edition 2020.1 on September 13, 2026. Results are retained with their
logs. Synthesis and licensed coverage execution remain outstanding.

An additional 6 November 2026 regression at source revision `14fb8e6` passed
**24/24 runs**, including three transaction-varying AXI4-Lite delay seeds with
the independent architectural reference checked after each retirement. New
logs are separate under `reports/varying-latency-2026-11-06/`; see
[results](docs/RESULTS.md) for the exact source and observed stall ranges.

A synthesizable educational 32-bit, non-pipelined processor with direct instruction fetch and AXI4-Lite data access. One master connects directly to one SRAM slave. There are no peripherals, pipeline stages, caches or interconnect.

## Architecture

```text
                       +--------------------+
                 PC -->| Instruction memory |-- instruction --+
                 ^     +--------------------+                 |
                 |                                            v
       +---------------------------------------------------------+
       | Core: decode / registers / immediate / ALU / branch / LSU|
       +--------------------+------------------------------------+
                            | request / completion
                            v
                     AXI4-Lite master
                            | AW, W, B, AR, R
                     AXI4-Lite slave
                            | synchronous single-port access
                       4 KiB data SRAM
```

The combinational CPU datapath executes ordinary instructions in one clock cycle. LW/SW require multiple cycles because AXI channels handshake independently and SRAM reads are synchronous. During a memory instruction the PC stays fixed and register writeback is disabled until completion. No second instruction is in flight. See [architecture](docs/ARCHITECTURE.md) and [memory map](docs/MEMORY_MAP.md).

The master latches each request, holds channel VALID and payload until acceptance, and retires it only after B/R. Its DONE state gives the CPU one completion cycle and prevents duplicate requests. The slave stores AW and W separately, supports either arrival order, observes WSTRB, and holds responses during backpressure. It arbitrates its single SRAM port in favor of a complete write over a queued read. AWPROT/ARPROT are present and driven zero; protection attributes are ignored by this unprivileged memory slave.

## Source organization

- `rtl/cpu/`: PC, 32-register file, field decoder, immediate generator, control, ALU, branch unit, LSU, core and shared enumerations.
- `rtl/axi/`: one-outstanding-request master and SRAM slave.
- `rtl/memory/`: direct instruction memory and synchronous SRAM.
- `rtl/riscv_soc_top.sv`: complete SoC with internal AXI connection and debug ports.
- `tb/axi_lite_if.sv`: synthesizable interface and MASTER/SLAVE/MONITOR modports, also used by RTL.
- `tb/`: OOP generator, virtual-interface driver/monitor, mailbox scoreboards, functional coverage, protocol checker, independent CPU reference model and delay model.
- `tb/tests/`: unit, core, SRAM, bus, reset, fault and SoC tests; `tb_top` runs the OOP slave/SRAM environment.
- `programs/`: checked-in HEX programs, address/encoding/disassembly listings and integration assembly.
- `scripts/`: ordered file lists and simulator launchers.
- `sim/`: shell entry point and source-list entry point; use `bash sim/run.sh` with ModelSim/Questa on PATH.
- `waves/`: waveform evidence and screenshot notes.
- `reports/`: coverage summary and explicit synthesis status.
- `logs/`: actual compiler/simulator results, regression summary and integration waveform.
- `docs/`: architecture, memory map, verification/test plans and measured results.

## Implemented instructions

| Group | Instructions |
|---|---|
| Register ALU | ADD SUB AND OR XOR SLT SLTU SLL SRL SRA |
| Immediate ALU | ADDI ANDI ORI XORI SLTI SLTIU SLLI SRLI SRAI |
| Memory | LW SW |
| Branch | BEQ BNE BLT BGE BLTU BGEU |
| Jump | JAL JALR |
| Upper immediate | LUI AUIPC |

This is the **31-instruction RV32I subset requested for Version 1**, not a claim of complete unprivileged ISA compliance. Byte/halfword CPU accesses, FENCE, ECALL/EBREAK, CSRs, privilege, interrupts and all ISA extensions are excluded. WSTRB byte writes are implemented and tested at the AXI/SRAM level.

All registers and buses are 32 bits; the register file has 32 entries with immutable x0. Shift amounts use five low bits. Comparisons and immediates distinguish signed and unsigned operations. JALR clears bit zero and rejects a target with bit one set.

## Reset, parameters and errors

Use a common clock and **synchronous active-low** `reset_n`, held low across at least one rising edge. Reset clears CPU/control state and registers, aborts incomplete AXI transactions, and clears response VALID. SRAM contents and its read-data register are not reset. A write already committed before reset is retained.

Top parameters: `IMEM_DEPTH=1024`, `SRAM_DEPTH=1024`, `RESET_PC=0`, `SRAM_BASE=32'h10000000`, `INIT_FILE="programs/integration.hex"`, `DEBUG=0`. Depths count words and must be positive; base addresses must be word-aligned and regions must fit the 32-bit address space. Non-power-of-two data depths are supported and tested. ISA and bus widths are intentionally fixed, not misleadingly parameterized as RV64-compatible.

Instruction memory pre-fills NOPs and loads `INIT_FILE` with `$readmemh`. Data words must be initialized before reads. Invalid AXI addresses return SLVERR without SRAM access. Illegal instructions, misalignment, fetch bounds violations and bus errors latch `debug_fault`; the CPU holds its PC until reset. No architectural exception/trap machinery is implemented.

## Simulation

Tested locally with **ModelSim Intel FPGA Starter Edition 2020.1**. Run commands from `riscv_axi_soc` unless stated otherwise. Put the simulator executables on PATH, or set `MODELSIM_BIN` for the PowerShell launcher.

```powershell
# Entire portable regression: 21 runs, including three random seeds.
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/run_regression.ps1

# One test, compiling the complete ordered source list.
powershell -NoProfile -ExecutionPolicy Bypass -Command "& ./scripts/run_stage.ps1 -Top soc_integration_test -Sources '-f','scripts/filelist.f' -SimArgs '+WAVES'"

# Regenerate the committed programs; requires Node.js, no npm packages.
node scripts/generate_programs.js
```

Questa, with a verification license:

```text
vsim -c -do scripts/run_questa.do
vsim -c -do "set TOP tb_top; do scripts/run_questa.do"
vsim -c -do "set TOP cpu_isa_test; do scripts/run_questa.do"
vcover report -details -cvg logs/tb_top.ucdb
```

`run_questa.do` enables `FULL_SV` and saves UCDB on exit. On Windows, `scripts/run_regression.ps1 -FullSV` exercises the full regression with a compatible simulator on PATH; use the Questa `.do` launcher when collecting UCDB databases.

Xcelium, with a verification license:

```bash
bash scripts/run_xrun.sh
```

`FULL_SV` enables SVA, covergroups/crosses and constrained randomization. The available Starter license compiles these sources but refuses to elaborate covergroups/randomization; it does not execute concurrent assertions. The portable path still uses classes, inheritance, virtual interfaces, mailboxes, seeded pseudorandom stimulus, procedural assertions, a memory scoreboard and explicit coverage counters. **Portable counters are not a UCDB/code-coverage report.** Full Questa/Xcelium execution remains unverified here; see [results](docs/RESULTS.md).

Icarus and Verilator were not available. Icarus generally cannot run this interface/class environment. No claim of complete Icarus or Verilator compatibility is made; use a simulator supporting the supplied SV interfaces/classes, or port a reduced harness. The RTL-only list is `scripts/rtl.f`; it must be invoked from the project root because it uses relative paths.

## Verification and expected output

Verification proceeds from ALU/register/decode/control unit tests through a standalone core, SRAM, slave/SRAM, master/slave/SRAM, SoC, layered AXI environment and full instruction reference model. [Verification plan](docs/VERIFICATION_PLAN.md) and [test plan](docs/TEST_PLAN.md) map features to checks.

Expected integration result:

```text
PASS SOC integration x3=30 SRAM[0x10000000]=30 x5=30 writes=1 reads=1 wait_cycles=9
```

The reference model checks each retired instruction's PC, register write enable, destination and result, then all final registers and initialized SRAM words. The complete ISA program reaches all 31 instruction bins and all 12 branch outcomes. AXI scoreboards compare actual monitored read data against independent byte-enabled reference storage. Protocol checks cover stalled VALID/payload stability, unsolicited responses and bounded completion. The 256-cycle completion bound is a verification environment assumption, not an AXI protocol timing requirement.

`DEBUG=1` prints cycle, PC, instruction, source operands, destination, ALU, writeback, memory request, master state, AXI handshakes/responses and SRAM activity. `+WAVES` on integration/OOP tests emits VCD under `logs/`. The integration test always enables the readable trace.

The independently qualified [AXI4-Lite response-order checker](docs/RESPONSE_ORDER_QUALIFICATION.md)
is now a required substep of `scripts/run_regression.ps1`: one legal case and
eight individually expected negative detections must pass after the 24
functional runs. The wrapper records the two counts separately and exits
nonzero for a missing tool, timeout, missing result, or unexpected diagnostic.
The checker detects early B/R under backpressure and same-edge dependency violations.
Its eight old-checker negative controls, corrected runs, measured VCD and
24-run regression evidence are reported separately. `run_regression.ps1` now
writes fresh output outside the historical `logs/` directory by default; pass
`-OutputDir <new-directory>` for a stable artifact path.

## Limitations and Version 2 candidates

No pipeline, interconnect, peripherals, MMU, cache, DMA, OS support or interrupts are included. SRAM is inferred synchronous RTL storage, not a transistor-level macro; synthesis, FPGA timing closure and hardware implementation have not been run. Instruction memory initialization/inference depends on the target tool. There is one CPU memory request in flight; the slave can buffer a read separately from a write but deliberately provides modest throughput. There is no hardware timeout if an external response never arrives.

Possible later work, only after an explicit scope change: additional byte/halfword CPU instructions, a larger ISA compliance suite, formal protocol proofs, synthesis/resource/timing reports and target-specific RAM inference validation. Licensed covergroup/SVA regression and additional seeds can also extend verification without changing the architecture.

## Bounded execution repair - 30 November 2026

The isolated repair at `9bcad21cd10b8e2edc2d721a881f927645f7dcbb` passed
16 runner controls, a focused unit test, and a clean detached **24/24 functional
baseline plus 1 legal / 8 expected-negative checker cases**, worker/outer exits 0.
The original DUT, benches, programs and historical evidence are unchanged.
See [execution contract](docs/EXECUTION_CONTRACT.md) and
[raw results and reproduction](reports/soc-execution-repair-2026-11-30/SUMMARY.md).

The separate [advanced capability draft PR #23](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/pull/23)
is **BLOCKED**: its two UVM/SVA simulation controls completed, but final report
acknowledgement exceeded its fixed bound, producing worker/outer exits 1.
This does not establish a completed advanced SoC environment. Coverage,
randomization, original advanced ALU/APB and physical implementation remain NOT RUN.

## Acceptance follow-up ? Stage 2 blocked, 30 November 2026

The [new separate report](reports/execution-acceptance-2026-11-30/SUMMARY.md)
records 15 focused and 31 complete execution controls passing at SoC
`91c33f81f0f8817886a7618e25b2260efb01e540`, with actual worker/controller/
observed-wrapper exits 0. These are execution controls, not HDL results.

The actual AMBA prerequisite-rejection control at
`8ebc14a6e898ddea77420622899db81d2bc70c1c` failed its precise-diagnostic check:
old incomplete evidence was rejected and no simulator launched, but the error
omitted the missing record's filename and labelled a read error as finalization.
Worker/controller/observed-wrapper and parent validation exited 1. No retry.
FINALIZATION_ONLY, fresh capability and full advanced SoC remain **NOT RUN**.
The historical two-simulation capability attempt remains overall FAIL.
Coverage/randomization/original advanced ALU/APB and physical milestones remain
NOT RUN. Neither review PR is merged.


## RV32I advanced execution follow-up ? 30 November 2026

The corrected loader/prerequisite evidence is now in a separate report at
[`reports/rv32i-advanced-continuation-2026-11-30/SUMMARY.md`](reports/rv32i-advanced-continuation-2026-11-30/SUMMARY.md).
At SoC `4c50d2236e4a38057d9145457f3bb2c1a81ee1d5`, focused and full runner
qualification passed 16/16 and 32/32; the actual prerequisite control passed,
`FINALIZATION_ONLY` recorded zero HDL, and the fresh capability gate at AMBA
`77d4e44a00bd17b00fb047b6ac755dcaa0dc1822` passed 2/2 with enclosing exits 0.
These results do not complete the advanced SoC milestone.

Targeted assertion plus smoke passed at AMBA
`c91b4b5aa12bb06596a5e88ced95813c56d30223`: one legal plus eleven individual
assertion detections; smoke 21 observations / 120 comparisons / 7 retired /
2 accepted and completed CPU requests. The broader `advanced-faults-01` run
then stopped producing evidence during Questa design optimization: it has a
clean compile, one simulator launch, no marker, no result JSON, no VCD and no
captured child/controller/outer exit. The 25-entry advanced inventory has no
accepted outcome for this run; its first observed functional case is incomplete.
Cause is unresolved. Stage 4 is **BLOCKED**; no unchanged retry was made. See
[partial-run status and byte manifest](reports/rv32i-advanced-continuation-2026-11-30/advanced-faults-01/PARTIAL_RUN_STATE.json).
