# SoC-local bounded execution repair

This repair does not change DUTs, benches, images, checker expectations or AMBA.
It does not qualify ALU recovery and does not reopen its terminal campaign.
The implementation is Windows-only; absence of the required platform or tools
is a failure, not an implicit portable fallback.

## Budgets fixed before the first qualification

| Operation | Seconds | Rationale |
| --- | ---: | --- |
| Git metadata / simulator version | 15 | Finite local metadata/version operation |
| vlib | 30 | Small library creation, previously unbounded |
| functional vlog | 120 | Previously unbounded; same scale as existing simulation cap |
| functional vsim | 120 | Existing limit preserved |
| checker commands | 60 | Existing default preserved |
| owned-process cleanup observation | 5 | Finite observation, not promised Windows teardown |
| individual log/report finalization | 5 | Bound the decision; late completion cannot PASS |
| standalone stage / checker | 330 / 900 | Covers setup, commands, cleanup and finalization |
| 24-functional plus checker aggregate | 3900 | Covers all existing 120/60-second limits and setup |
| runner qualification outer | 180 | Finite serial inventory; no HDL |

The outer command deadline includes worker setup, command execution, source
hashing, file operations and detailed finalization. Outer cleanup adds at most
the five-second observation loop and finalization a separate five-second
decision. Native OS calls are not a guarantee of hard real-time teardown.
If completion cannot be established within the observation budget, return
nonzero, retain unresolved identities and suppress dependent launches.

## Ownership and evidence

`soc_exec.py` uses documented `CreateProcessW(CREATE_SUSPENDED)`, creates a job
with KILL_ON_JOB_CLOSE and no breakaway, assigns the suspended root, verifies
membership and only then calls ResumeThread. Descendants inherit job containment.
No elevation, process-name killing or unrelated taskkill is used.

Root and observed job-member process handles are retained. PID, creation
FILETIME, zero-time wait results, exit-query API success/value, membership and
job process count are recorded. Completion requires signalled retained handles
and an empty job observation, within the relevant deadline. Root exit alone is
neither success nor failure; membership snapshots and waits are not atomic.
Observation continues until the original command deadline (never reset). A process that
exits before a member handle can be opened is separately recorded after a job
membership recheck. A root exit with remaining members at the command deadline
is a failure and triggers owned cleanup. Termination success and job closure are recorded independently;
neither substitutes for signalled process handles. A timed-out command stays
failed even when cleanup succeeds.

Direct output files replace inherited stdout pipes as a completion barrier.
Logs have a 16-MiB read allowance. File finalization uses a bounded caller
decision and records errors; an uncompleted operation cannot authorize further
work. The enclosing job bounds the worker containing those operations. This is
a small execution utility, not a durable receipt service or tracing framework.

Microsoft API references: [Job Objects](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects),
[CreateProcessW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw),
[QueryInformationJobObject](https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-queryinformationjobobject).

## Historical execution-repair inventory

`qualify_soc_exec.py` originally declared 15 required cases before execution.
The corrected snapshot/exit handling adds one necessary native control, for 16:

1. success_exit: actual native zero exit plus required output.
2. intentional_nonzero: actual native exit 7.
3. startup_failure: absent executable, no child launched.
4. compiler_timeout: finite fixture, 1.5-second command bound, actual cleanup.
5. root_exit_descendant: root exits zero with a live owned descendant.
6. descendant_output: live descendant inherits direct stdout resource.
7. missing_marker: actual successful child, required marker absent.
8. unexpected_fatal: actual zero-exit child prints an intentional fatal.
9. finalization_error: actual report write to an existing directory fails.
10. suppressed_inventory: actual startup failure suppresses remaining commands.
11. aggregate_deadline: earlier 1.5-second enclosing deadline controls a child.
12. unconfirmed_completion_decision: explicitly **synthetic** incomplete receipt
    verifies rejection/suppression, not native cleanup qualification.
13. stage_preflight: actual stage entry with absent simulator tools.
14. checker_preflight: actual checker entry with absent simulator tools.
15. aggregate_preflight: actual aggregate entry and all 24 suppressed variants.
16. short_descendant_completion: root exits first, descendant naturally completes
    within the unchanged five-second command bound; no termination request.

Fixtures naturally end within 20 seconds even if owned cleanup cannot complete.
The two descendant cases require retained root/member handles and actual cleanup
confirmation. No unrelated crash, missing receipt or timeout can count as an
expected control detection. Stop on first unresolved case and account for every
remaining entry as NOT RUN. No unchanged retry is in the plan.

## Validation order and source policy

Parse/review source; commit candidate; run the named qualification once. Correct
only demonstrated implementation defects with preserved failed evidence, affected
controls first, then complete qualification. Stop for unresolved native problems.
After qualification passes: focused unit_test; then a clean detached LF checkout
of the exact commit runs all 24 functional variants and separate one-legal/eight-
negative checker gate. Only their success makes new advanced work eligible.

Choose `core.autocrlf=false` on checkout and compare actual file SHA-256 to Git
blob bytes. Source and working bytes are recorded separately. Generated `work`,
transcript and program copies live under fresh output/build directories.
File lists are expanded to absolute source/include paths, while relative
`programs/*.hex` defaults retain their original meaning in the build directory.
Standalone `-SkipCompile` now fails explicitly: library reuse is limited to
the aggregate's own build. Existing other entry-point arguments are retained.

Execution commands (qualification is the prerequisite, not a claimed PASS):

```powershell
$env:SOC_PYTHON = 'C:\Users\CG\AppData\Local\Python\pythoncore-3.14-64\python.exe'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONOPTIMIZE = '0'
# TEMP/TMP and every output must point to fresh task-owned USB paths.
& $env:SOC_PYTHON -B scripts/qualify_soc_exec.py --output-dir <fresh-qualification-output>
if ($LASTEXITCODE -ne 0) { throw 'Execution prerequisite failed; stop' }
# Only when the prerequisite passes:
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/run_stage.ps1 -OutputDir <fresh-focused-output>
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/run_regression.ps1 -OutputDir <fresh-baseline-output>
```

Coverage, constrained randomization and original advanced ALU/APB remain NOT RUN.
Runner qualification alone is not HDL, UVM, SVA or physical implementation proof.

## Current acceptance inventory and blocked gate

The authoritative current inventory is
[`scripts/qualification_inventory.json`](../scripts/qualification_inventory.json):
31 named cases, retaining the 16 above and adding 15 acceptance/finalization
controls. Use the observed enclosing-exit command in
[EXECUTION_ACCEPTANCE.md](EXECUTION_ACCEPTANCE.md); worker/controller candidate
JSON alone is insufficient for downstream qualification. Expected counts are
derived from that inventory. The historical direct command above does not
produce the independently observed bundle now required by AMBA.

The [new evidence](../reports/execution-acceptance-2026-11-30/SUMMARY.md)
records 31/31 passing at its exact candidate, but the separate actual AMBA
prerequisite-rejection diagnostic control failed. Stage 2 is blocked. No
FINALIZATION_ONLY integration or new simulator run was attempted; no advanced
SoC completion is claimed. Correct the specific missing-record diagnostic before
proceeding under a new correction, preserving this failure.
