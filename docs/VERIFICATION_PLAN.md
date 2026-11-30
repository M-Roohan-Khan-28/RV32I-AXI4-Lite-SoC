# Verification plan

| Feature | Test | Expected behavior | Method | Coverage goal |
|---|---|---|---|---|
| ALU | unit_test | Correct wraparound, signed compare, logic and masked shifts | Directed independent constants | All ten operations |
| Register file | register_file_test | Async reads, synchronous writes, ignored x0 writes, reset | Check all registers, disabled write and reset | x0–x31 |
| Immediate/decoder | decode_test | Correct fields and sign extension | Boundary vectors for I/S/B/U/J | Positive/negative signed formats; U pattern |
| Control/branch | control_test | Legal decode, reserved encoding rejection, signed/unsigned conditions | Direct control checks and comparison matrix | All six branch functions |
| Core without AXI | cpu_test | Arithmetic in one datapath, branches/jumps change PC | Short program with expected registers | ADD ADDI SUB BEQ JAL |
| CPU instruction behavior | cpu_isa_test | Correct retirement PC, destination, value and write enable | Independent architectural class model | All 31 requested instruction IDs |
| Branch outcomes | cpu_isa_test | Both taken/untaken; negative displacement loops | Model next-PC checking | 6 x 2 = 12 outcomes |
| CPU memory wait | delayed_core_test | Stable PC/request; no early writeback/retirement | Full program through independently delayed channels | Reads/writes; 100+ wait cycles |
| Transaction-varying memory latency | varying_latency_core_test | Stable PC/request, no early retirement, correct architectural registers after each retirement and final SRAM | Per-channel deterministic delay varies by accepted transaction; seeds 1, 17, 2026 | Four writes, five reads, distinct AW/AR stall lengths per seed |
| Fault suppression | fault_test | Halt with no invalid register write; errors propagated | Ten directed illegal/alignment/bounds cases | All defined error classes |
| SRAM | sram_test | Synchronous reads; byte-lane write enables | Write/read expected constants | First/middle/last, all 16 strobes, reset retention |
| Slave independence | axi_slave_test | AW/W can arrive either way; stable B/R | Directed bus tasks and protocol checker | AW first, W first, together |
| Master sequencing | axi_master_test | Independent channel completion, correct errors and no duplicate | Master + delay gates + slave + SRAM | All five delayed channels; three AW/W orders |
| AXI reset/arbitration | axi_reset_test | Aborted partial requests do not leak; completed SRAM writes persist | Reset with AW-only, W-only, stalled B/R; concurrent read/write | Four reset phases, single-port priority, depth 3 |
| OOP memory data | tb_top / axi_test | Observed reads match byte-enabled reference storage | Passive monitor -> mailbox -> scoreboard | 1586 checks/seed, zero failures |
| AXI traffic coverage | tb_top | Legal transactions exercise categories | Explicit counters and optional covergroup | R/W, 4 regions, 16 strobes, 3 orders, RAW/repeated, 5 stall channels |
| Protocol safety | AXI tests/integration | VALID and payload stable under backpressure; no orphan B/R | Procedural assertions + optional SVA | AW/W/AR/B/R checks active |
| Protocol progress | AXI tests/integration | Accepted complete requests finish | 256-cycle bounded checker + optional SVA | Reads and writes; known bounded environment |
| End-to-end SoC | soc_integration_test | x3=30, memory=30, x5=30 | Program, state checks and exact bus counts | Fetch/decode/ALU/store/read/writeback |

## Layered environment

`base_test` defines the common test contract; `axi_test` extends it and runs `environment`. The generator uses a typed mailbox to send transaction objects. The driver converts them to pin activity using a virtual interface and independent AW/W tasks. The monitor samples handshakes at rising edges and reconstructs transactions only after response completion. Separate mailboxes deliver immutable completed observations to scoreboard and coverage. Stimulus changes on falling edges, avoiding sampling races with clocked RTL.

The reference memory is independent of the DUT; initialization comes from observed writes. A four-bit known-byte mask prevents silently comparing uninitialized words. Monitored read data remains four-state logic, so X values are not converted to zero. The driver never tells the scoreboard what a read should return.

The OOP driver issues sequential transactions. Concurrent read/write arbitration and reset during transactions are covered separately by `axi_reset_test`. This keeps the educational class monitor simple and consistent with the one-request CPU master.

The CPU reference model decodes raw instructions independently and implements architectural arithmetic/PC/memory effects without using the RTL control, ALU or immediate functions. Generated programs include negative immediates, masked shifts, rd/rs dependencies, x0 writes and loads, loop branches, JAL/JALR links and SRAM boundary operations.

## Coverage interpretation

Portable coverage counters report bins actually observed, not an estimated simulator coverage percentage. Required counters are checked before tests may PASS. Instruction IDs 0–9 are R-type ALU operations in README order; IDs 10–18 are immediate operations, 19/20 are LW/SW, 21–26 are branches, 27/28 are JAL/JALR and 29/30 are LUI/AUIPC. `7fffffff` means all 31 instructions; branch mask `fff` means all 12 outcomes.

`FULL_SV` additionally provides functional covergroups with instruction/branch crosses and AXI operation/region crosses. Detailed covergroup bins include zero and nonzero channel stalls; the delayed OOP harness alone does not guarantee every optional zero-delay bin. Full covergroup closure must be measured with a licensed simulator, not inferred from the portable mask. No statement/branch/toggle code-coverage goal has been claimed as achieved.

SVA `disable iff` disables checking during reset. The completion bound assumes the peer eventually supplies both write channels and accepts responses; AXI itself has no maximum response latency. A write liveness obligation begins after both AW and W are accepted. Read liveness begins after AR acceptance. Testbench timeout remains the final guard against an incomplete channel that never handshakes.

## Acceptance

All required portable directed, ISA and integration tests must compile, elaborate and PASS with no scoreboard/procedural assertion failures. Full feature sources must compile. Runtime covergroup/constrained-random/SVA execution is a separate acceptance item requiring a supported simulator license; its local status is explicitly recorded in RESULTS.md. Hardware timing, synthesis and ISA compliance certification are outside this simulation deliverable.

## Advanced deterministic milestone preparation: 30 November 2026

**Status: BLOCKED before execution.** The requirements below were derived from
SoC source `dd574d8fa19810db110844d8f79b3862a7a93190` and companion AMBA main
`b91fbc60d3a37d89a071aa0fe9d0199f1a08a51c`. This is an analysis/documentation
change, not an implemented UVM environment or a new passing regression.
[Machine-readable preflight](../reports/rv32i-execution-preflight-2026-11-30/STATUS.json)
records source hashes, dependency findings and explicit unexecuted status.

### Execution prerequisite and dependency audit

The standalone dependency chain is `run_regression.ps1` -> `run_stage.ps1`,
followed by `run_checker_response_order.py`. It does not import ALU recovery.
However, `run_stage.ps1` invokes vlib/vlog without wall-clock bounds (lines
14-17); after its 120-second root wait it uses root-only `Kill()`, unbounded
`WaitForExit()` and unbounded redirected-output task completion (lines 33-35).
It does not record retained creation identities or confirm all owned descendants
complete. The checker runner has per-command `subprocess.run` timeouts, but no
owned-descendant completion receipt; its Git queries also lack explicit bounds.
The standalone aggregate has no whole-invocation deadline. These are inspected
control-flow gaps against this milestone's execution contract, not new runtime
failures or retrospective invalidation of historical simulator results.

The reusable AMBA AXI4-Lite environment's `run_axil_uvm.py` imports
`advanced_sim.run` at AMBA main. That helper starts a Windows process group,
uses `taskkill /PID /T /F` on timeout, discards the taskkill result and has no
retained owned-tree completion proof. Its timeout path can raise again before
writing the final log/record. Existing cache/AHB/VGA synthetic runner controls
exercise decision predicates on records; they do not establish native lifecycle
completion. The shell/Tcl entry points likewise supply no suitable enclosing
owned-process wall-clock/cleanup contract for this Windows milestone.

AMBA main contains no `process_lifecycle.py`; that implementation is on the
separate blocked ALU recovery branch. Its final unchanged-source reassessment
remains **15 PASS / 1 FAIL / 10 NOT RUN**, with Stages B-D NOT RUN and no retry
permission remaining. It must not be imported here. The older ALU outer helper
is not selected as a workaround merely because earlier executions succeeded.
No native-process framework, lifecycle control, decoder or ALU test is added or
executed by this change.

**Required prerequisite:** identify a suitable bounded execution path and
independently demonstrate its exact current inputs, command/whole-run bounds,
owned PID/creation containment, timely completion/cleanup, persistent failure
records, suppression of dependent launches, and handling of missing tools,
missing markers, unexpected diagnostics and timeouts. Existing per-case bounds
must not be loosened to obtain PASS. No such path is qualified by this preflight.
If it remains unavailable, dependent implementation/execution stays UNVERIFIED
or NOT RUN; no HDL or optimizer invocation is eligible.

### Requirements-to-tests matrix

Names prefixed `soc_` below are **proposed tests, not executable inventory
entries or measured counts**. Existing tests stay required separately when
execution becomes eligible. No future comparison total is preselected.

| Requirement / configuration | Named test or existing anchor | Independent oracle / observations | Qualification and accounting requirement |
| --- | --- | --- | --- |
| 31 supported instructions, default 32-bit core | `soc_isa_retirement`; existing `cpu_isa_test`, program variants | Independent instruction image, decoder and architectural register/PC model; inspect retirement/debug ports | Corrupt fetched instruction or writeback separately; exact intended diagnosis; compare each retirement and terminal PC |
| x0, dependencies and suppressed writes | `soc_register_contract`; `register_file_test` | Model x0=0, independent register values, operand-observing instructions | Legal x0 destinations; wrong x0 write/read controls; no DUT array as expected value |
| Signed/unsigned arithmetic, wrapping and masked shifts | `soc_alu_boundaries`; `unit_test`, `decode_test` | Explicit width-32 arithmetic, signed comparison, shifts 0/1/31/32/63 and immediate endpoints | Separate data/sign/shift mutations; instruction bins and executed vector count reported independently |
| Six branch conditions, forward/backward targets | `soc_branch_outcomes`; `control_test`, `branch.hex` | Independent signed/unsigned comparisons and sign-extended B immediate | Both outcomes per condition; wrong next-PC control; compare observed instruction to expected image |
| JAL/JALR, LUI/AUIPC and illegal target alignment | `soc_jump_upper`; `cpu_test`, `fault_test` | Expected link PC+4, independent U/J/I immediate, JALR bit-zero clearing | Legal odd input target vs illegal bit-one target; no retirement/writeback on fault |
| LW/SW, initialized memory and full-word CPU strobes | `soc_memory_architecture`; `load_store.hex` | Byte-addressed expected memory, known-byte masks; CPU SW always 1111 | Wrong address/data/returned load controls; no uninitialized-read PASS |
| PC and full request stability under memory stalls | `soc_request_stalls`; `delayed_core_test`, `varying_latency_core_test` | Snapshot PC, direction, address, write data and strobes while completion pending | Independent AW/W/AR/B/R stalls; no early retirement/writeback; named stability negatives |
| Request-to-bus-to-retirement exactly once | `soc_request_accounting` | Passive CPU acceptance and AXI monitors; per-request epoch/identity retained through response and retirement/fault/reset | Legal identical-data duplicate-write and duplicate-read controls; reject second transaction/response; counters reconcile cancellations |
| AW-first, W-first and simultaneous acceptance | `soc_channel_order`; `axi_master_test`, `axi_slave_test` | Independent accepted-channel queues and public-pin payloads | Legal ordering controls; independent stalls and W-before-AW peer; bounded progress only under stated assumptions |
| Response eligibility including READY low | `soc_response_eligibility`; existing `checker_response_order_test` | Pre-edge AW/W/AR state at BVALID/RVALID assertion | Preserve separate 1 legal + 8 negative procedural qualification; add separately identified SVA controls, including same-edge violations |
| Five-channel stalled payload stability | `soc_channel_holds`; `axi_protocol_checker` | Prior-edge VALID/payload snapshots, not driver predictions | One legal hold and individually attributable malformed control per channel; no invented idle-payload stability obligation |
| Address and byte-enable behavior | `soc_bus_memory_map`; `sram_test`, `axi_slave_test` | Full byte-address range/alignment checks before index conversion; expected little-endian bytes | All 16 WSTRB values, zero-strobe no-op, first/last/just-outside addresses; address-alias and disabled-lane faults |
| Legal parameter configurations | `soc_parameter_map`; depth-3 `axi_reset_test` | Model configured bases/depths independently; default plus depths 1/3/1024 | Parameterize currently fixed-map model first; no all-parameter compliance claim |
| Pending-reset cancellation and committed retention | `soc_reset_accounting`; `axi_reset_test` | Separate pending CPU/channel state and independently checked committed SRAM-port writes | AW-only, W-only, pending read, stalled B/R, completion/reset overlap, repeated reset/refill; stale response and lost-commit controls |
| Illegal instructions / alignment / bus / fetch faults | `soc_fault_contract`; `fault_test` | Expected unsupported-encoding and address classification, held PC, suppressed writes/requests | Legal control for each fault category; fault-reset recovery; distinguish fault termination from successful retirement |
| Bounded progress | `soc_progress_contract` | Request ages with an explicit finite responder/stall schedule | Drop-response control must yield intended progress diagnostic and nonzero child, not unrelated crash or host timeout |
| Existing portable suite retained | `run_regression.ps1` inventory | Existing independent models and checkers, kept separate | 24 source-defined functional variants plus 1 legal / 8 expected-negative checker cases; actual counts/exits must be observed anew |
| Runner result handling | `soc_runner_qualification` (not implemented) | Exact named inventory, command receipts, markers, hashes and source locks | Missing tool/marker, compiler error, wrong exit, unexpected fatal, partial inventory and unconfirmed process completion cannot PASS |

### Planned reusable environment and legal/negative controls

AMBA is the established home for reusable environments. If execution eligibility
is restored, add a separate processor/SoC environment there and keep this
repository's adapter and reproduction instructions focused. Reuse the
architectural model's independently expressed operations, while addressing its
fixed map, observed-instruction dependence and lack of reset/commit accounting.
Use real UVM sequences/sequencer/driver for configurable responders and program
configuration, passive CPU/AXI/SRAM-port monitors, and independent architectural
and transaction scoreboards. Do not connect expected values to DUT decoder,
ALU, state machine or memory-array internals.

Assertions must be separated from the existing `FULL_SV` switch, which enables
covergroups and constrained randomization as well as SVA. Use the installed
qualified Questa/UVM configuration only after the execution gate is established;
its presence on disk is not a new runtime qualification. Each assertion needs a
legal control and individually identified expected violation. Each data/address,
duplicate, retirement, reset or progress fault needs an unmodified passing
control, exact mutation/input hashes, the intended diagnostic and nonzero child
wrapper exit. Unrelated elaboration errors, crashes or host timeouts are failures,
not fault-detection successes. Reset cancels obligations explicitly; it does not
turn earlier committed memory effects into uncommitted requests.

### Completion accounting and fixed validation order

Within each reset epoch, reconcile accepted CPU requests with successful
completions, error/fault completions, reset cancellations and still-pending
requests. For each write separately track AW, W, B and committed memory effects;
for reads track AR, R and delivered CPU data. Across epochs retain cumulative
cancellation/commit totals. At scenario end there must be no unexplained pending
work, duplicate response/retirement, missing expected result or unmatched model
observation. Successful completion, expected fault termination and cancellation
must remain distinct. This is a specification for future checkers, UNVERIFIED.

After the prerequisite is resolved, predeclare an exact executable inventory
and input locks, then run serially: runner/readiness gates; focused functional
and legal controls; expected-negative assertion/oracle/fault controls; complete
required suite including the separate portable gate; clean detached locked-source
validation. Stop on unresolved infrastructure failure and mark downstream entries
NOT RUN. Repeat only for a predeclared validation stage or documented material
correction, never until unchanged code happens to pass. No RTL correction is
justified by this source-only preflight.

Record actual seed/configuration, observed counts and command/aggregate exits,
including failures and suppressed cases. Retain existing seeds 1/17/2026 for the
portable latency variants; record any separately selected deterministic UVM seed.
Measured figures are planned for retirement through stalled load/store, independent
AW/W order, response backpressure and reset-after-commit. Generate them only from
actual VCDs, with capture and committed-byte hashes, signal mapping and timescale.
No new waveforms exist for this blocked milestone. No validated aggregate command
exists yet; do not present a guessed script name as reproducible evidence.

Functional coverage, constrained randomization and the original licence-blocked
advanced ALU/APB environments remain NOT RUN. Full RV32I or AXI compliance,
coverage closure, formal proof, synthesis, timing, FPGA and hardware are OUT OF
SCOPE. A passing deterministic subset would not establish those milestones.
