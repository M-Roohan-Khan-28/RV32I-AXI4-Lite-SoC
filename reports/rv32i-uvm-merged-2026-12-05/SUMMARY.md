# Bounded deterministic RV32I AXI4-Lite UVM/SVA: merged-source closeout

5 December 2026, Pakistan time. **Accepted: 25/25 required inventory entries; worker, controller and actual enclosing wrapper exits 0/0/0.** This is a new execution from fresh detached GitHub merged-source checkouts, not a relabelled premerge result.

## Exact source and merge identities

- [AMBA implementation PR #23](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/pull/23): reviewed `c37e96562aaaa6a0a3ee846add49057ff863065d`, normal merge/tested AMBA **`f41d9daf1d7e7260113c3709c7c83ebcdc77102a`**.
- [SoC PR #6](https://github.com/M-Roohan-Khan-28/RV32I-AXI4-Lite-SoC/pull/6): reviewed `47f3feac5aed413137ef54c9616d5d8dfaff106f`, normal merge/tested DUT and executor source **`5fa85d0db3ec959defdf602d9c614fd145dfcb14`**.
- Inventory revision: `c37e96562aaaa6a0a3ee846add49057ff863065d`. The only pin delta was old SoC `4c50d2236e4a38057d9145457f3bb2c1a81ee1d5` to the merge above; all 76 SoC execution bytes match. Cases, seed and limits did not change.
- Latest actual changes to runner `run_rv32_soc.py`: `8666cff8a5edac1380ff9a615b2e4564d6ec89f7`; journal: `446d531c0dcfc541bd8172aff830f9a7a79b05bd`; executor `soc_exec.py`: `91c33f81f0f8817886a7618e25b2260efb01e540`. Full tested snapshots are the two merge SHAs, and all input hashes are retained in the run intent/results.
- Owner was verified as M-Roohan-Khan-28 / 270144410 before writes. Required review/check/protection state and exact heads were checked; no force push or bypass.

## Actual accepted results

| Scope | Result | Actual parent / outer exits |
|---|---|---|
| Exact merged SoC executor qualification | 32/32 PASS | 0 / 0 |
| Controller at reviewed AMBA lock and merged SoC | 5/5 PASS; includes four journal controls | 0 / 0 |
| Complete merged-source inventory | 25 PASS, 0 FAIL, 0 INCOMPLETE, 0 NOT RUN | worker/controller/observer 0 / 0 / 0 |
| Functional scenarios included above | 16/16 PASS | all native simulations 0 |
| Assertions included above | 1 legal + 11 individually identified negative controls | simulation 0; exact detection inventory |
| Faults included above | 7/7 intended diagnostics; each child wrapper exits 1 | parent accepts intended failure |
| Portable baseline included above | 24 runs; separate checker 1 legal + 8 expected negatives | all wrappers 0 |

The inventories use different units, not combined coverage. The independent model, expected diagnostics and required markers remain mandatory. The full enclosing interval was 400.55855259999953 seconds. All 76 SoC and 11 AMBA input hashes matched after execution. All 1,143 worker-retained and 1,157 observer-retained handle entries were signalled; no unresolved owned identity remained. These are retained entries, not unique-process counts. Accepted bundle hashes and finalization markers were verified separately from candidate PASS labels.

Advanced simulator: Questa Altera Starter FPGA Edition-64 vsim 2025.2 Simulator 2025.05 May 31 2025. Portable baseline: Model Technology ModelSim - INTEL FPGA STARTER EDITION vsim 2020.1 Simulator 2020.02 Feb 28 2020. Python 3.14.3. Deterministic seed `682016495`; portable baseline also retains its own recorded varying-latency seeds. Compile/simulation limits remain 120 seconds, advanced 3600, portable 3900, enclosing 7800, cleanup/persistence 5; qualifier enclosures remain 180.

## Exact measured inventory

| Case | Status | Observations / comparisons or separate qualification |
|---|---|---|
| assertion_qualification | PASS | 1 legal / 11 negative |
| smoke | PASS | 21 / 120 |
| isa_aw_first | PASS | 351 / 1012 |
| isa_w_first | PASS | 351 / 1012 |
| isa_simultaneous | PASS | 281 / 802 |
| isa_varying_stalls | PASS | 411 / 1191 |
| reset_aw_only | PASS | 637 / 1649 |
| reset_w_only | PASS | 637 / 1649 |
| reset_ar_pending | PASS | 642 / 1682 |
| reset_b_held | PASS | 639 / 1661 |
| reset_r_held | PASS | 645 / 1694 |
| reset_before_cpu_completion | PASS | 639 / 1664 |
| depth_one_smoke | PASS | 21 / 120 |
| depth_three_smoke | PASS | 21 / 120 |
| illegal_instruction | PASS | 7 / 50 |
| misaligned_store | PASS | 9 / 54 |
| out_of_range_store | PASS | 13 / 80 |
| fault_data | PASS | intended child wrapper exit 1 |
| fault_address | PASS | intended child wrapper exit 1 |
| fault_control | PASS | intended child wrapper exit 1 |
| fault_duplicate_write | PASS | intended child wrapper exit 1 |
| fault_duplicate_read | PASS | intended child wrapper exit 1 |
| fault_fetch | PASS | intended child wrapper exit 1 |
| fault_progress | PASS | intended child wrapper exit 1 |
| portable_baseline | PASS | 24 runs + 1/8 checker |

The W-first/AW-first/simultaneous scenarios each observed four intended orderings. Varying-stall AW/W/B/AR/R counts were 22/20/29/33/36. All six reset scenarios each record one reset and one cancelled request with reconciled channel/commit accounting. Full case data, raw logs and receipts are in [RESULTS.json](RESULTS.json) and [raw execution](raw/inventory-merged/results.json).

## Waveform and byte provenance

Six [measured figures and manifest](raw/figures-merged/MANIFEST.json) are cropped from this run’s actual VCDs: address-first, data-first, simultaneous write, read stalls, pending-B reset and pending-R reset. They illustrate measured signals; scoreboards and assertions determine correctness. The renderer preserves final VCD values per tick and does not reconstruct delta-cycle causality. Original VCD bytes are committed with scoped `-text`. Metadata records captured SHA-256, expected committed-byte SHA-256, newline counts and exact crop ticks. The [copy map](RAW_COPY_MAP.json) and FILE_HASHES.json retain exact bytes. No ETL/XML, compiled simulator libraries or unrelated logs are published.

## Reproduction and preservation

[Executed reproduction commands](REPRODUCE.md) retain exact source locks and the existing external acceptance observer. The two SHA-pinned checkouts are distinct from this later evidence-only commit, so the report does not lock to itself. [Merge/preflight/acceptance records](raw/MERGED_ACCEPTANCE.json) and [executed command](raw/merged-inventory-intent.json) are retained.

The [premerge execution](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/cdb8fae2d85e5177b8ba8cce999195aeeadbdd4f/reports/rv32i-internal-drive-2026-12-05/SUMMARY.md) remains separate. The [previous USB failures](https://github.com/M-Roohan-Khan-28/AMBA-Protocol-Verification/blob/5a226771de9e489e3aa7585dc505b28074a2ead1/reports/rv32i-reporting-observed-2026-12-05/SUMMARY.md) remain valid and unchanged. Moving the declared execution environment to C: permitted accepted executions but does not establish a USB, filesystem, scheduler, antivirus or OS cause, or general lifecycle repeatability. No production runtime/RTL correction was made in this closeout. The prepared external W-first diagnostic only needed two existing observation arguments forwarded; its old-signature rejection and successful actual diagnostic are in the premerge report.

Existing releases, histories, licences and attribution remain unchanged. Previously policy-denied USB root HANDOFF.md, PORTFOLIO_STATUS.md and CHECKPOINT.json were not modified; they remain stale. New task-local records are maintained separately.

## Scope limitations

Functional coverage, constrained randomization and original licence-blocked advanced ALU/APB environments remain **NOT RUN**. This validates the bounded 31-instruction RV32I subset, deterministic single-master AXI4-Lite SRAM scenarios and the stated controls. It does not establish complete ISA/AXI compliance, peripheral integration, cache/refill/replacement/coherence, coverage closure, synthesis, timing, FPGA or hardware results.
