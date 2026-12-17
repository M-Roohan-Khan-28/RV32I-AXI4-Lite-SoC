# What happened to 105 CPU requests?

In the 16 functional traces from the [merged SoC run](../../reports/rv32i-uvm-merged-2026-12-05/SUMMARY.md), 99 requests reached a terminal response (including faults) and six were cancelled by reset. The independent pin counts agree with all 16 logs.

| Observation | Count |
| --- | ---: |
| Address accepted first / data first / same edge | 19 / 19 / 12 |
| AW / W / B transfers | 49 / 49 / 47 |
| AR / R transfers | 55 / 53 |
| AW / W / B / AR / R stall cycles | 183 / 169 / 228 / 261 / 283 |

A write whose first channel transferred before reset still contributes to ordering. One reset caught AW alone and one caught W alone. Two interrupted reads after AR, one interrupted a write with B held, and one followed B acceptance before CPU completion. A stalled channel counts once per rising edge, so channel counts may overlap.

## Reproduce offline

From the repository root in a full Git checkout, with Git 2.53 and Python 3.14 or compatible versions, run

```sh
python3 -B tools/trace_review/soc_matrix.py
python3 -B tools/trace_review/test_soc_matrix.py
```

The [checker](soc_matrix.py) authenticates local log and VCD bytes against the Git tree at `60401d070c85bf0729f392d038f21de47981d9b3`. A shallow clone lacking this tree needs the original history. No network or simulator is used. Both commands exited 0. [Measured counts, input locks and hashes](measurements.json) · [Five test results](tests.log).

Sample before the rising edge, using master-side request channels and slave-side responses. Check eligibility against previously accepted transfers before counting current handshakes. Track asynchronous reset separately. The single-outstanding design permits one CPU request at a time. Four in-memory negative controls perturb ordering, reset expectations, evidence identity and stall counts.

This review excludes the other nine inventory entries. It does not rerun HDL, rescore instruction semantics, measure functional coverage or demonstrate full AXI or ISA compliance.
