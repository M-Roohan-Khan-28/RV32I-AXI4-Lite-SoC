# Execution acceptance (candidate, controller, observed exit)

`results.json` and `outer.json` are candidate records. Neither independently
authorizes downstream success, even if its result status is PASS. The controller
checks actual worker completion and exit; only after its bounded outer write,
flush, fsync, close and acknowledgement does it emit `EXECUTION_FINALIZED` with
both byte hashes. The independent caller in `observe_execution.py` observes the
controller's actual exit and all retained owned processes through the existing
Windows job/handle implementation, and records those completed observations.

A consumer validates all three records and the controller log, their byte hashes,
the unique finalization marker, worker/controller exits and owned completion.
Qualification additionally requires the full clean source revision, current raw
input hashes, Python identity, exact versioned inventory, ordered case outcomes
and derived counts. A missing or stale bundle is rejected before simulator use.
The observation file does not certify its own write: its producer returns failure
if persistence fails; a later consumer must read the complete hash-linked bundle.
There is no recursive acknowledgement-file chain. These are local execution
records, not cryptographic attestations against a malicious author.

`qualification_inventory.json` is authoritative. The historical 16 controls are
retained, with 16 focused finalization/acceptance controls. The old-versus-new
decision fixtures are synthetic, use the historical 16-name/count contract and
cannot establish native cleanup or filesystem behavior. Timely save and immediate
error use real file I/O. Late completion and acknowledgement cases use controlled
in-memory callbacks and tighter fixture-only bounds; production persistence stays
at five seconds, including fsync. Native ownership and deadlines are unchanged.

Finalization phase timestamps are held in bounded memory and printed after the
measured decision. A late callback remains a failed deadline. These new observations
do not localize the cause of the historical unconfirmed finalization.

Use clean detached LF checkouts (`core.autocrlf=false`) so raw input identities
match. The one-command observed qualification, with fresh OUTPUT, is:

```powershell
python -B scripts/observe_execution.py --output OUTPUT --cwd . --budget 180 -- python -B scripts/soc_runner.py qualification --output-dir OUTPUT --existing-output
```

The caller's actual exit must be checked. `--qualification-case acceptance`
selects only the 16 focused controls and cannot qualify downstream execution.

Bundle diagnostics now distinguish BUNDLE_READ_FAILED, BUNDLE_READ_TIMEOUT and
BUNDLE_PARSE_FAILED, with the exact member, attempted operation, original wrapper
cause and available observations. No extra existence probe is used. Unavailable
OS errno/type information is not inferred from text. The original wrapper cause
is retained even where its historical label says FINALIZATION_ERROR.
The 32-case inventory retains all previous 31 and adds bundle_loader_diagnostics:
valid bundle, missing observation, directory read, JSON parse, encoding parse,
synthetic timeout classification and unchanged hash rejection (seven substeps).
Actual native completion is not inferred from those synthetic bundle receipts.
