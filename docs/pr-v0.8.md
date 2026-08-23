## Summary

This Draft introduces the SecMind v0.8 RC trusted-admission runtime on top of v0.7.1. It preserves the canonical
DeepSeek response as an immutable Primary receipt, compiles bounded evidence-gap work, and permits supplemental
findings only through fail-closed Admission.

Key changes:

- immutable Primary receipts, baseline projections, admission snapshots, and public evidence-gap APIs;
- deterministic post-response precision gating without mutating provider output;
- one authoritative Java weak-digest semantic worker with assignment-kill, bounded def-use, immutable input/hash
  binding, and non-security checksum/ETag exclusions;
- ticket-bound Worker tool-call budgets plus invocation, fence, manifest, unit, Finding, Evidence, and CAS identity
  validation;
- deterministic DAG dependency repair and source-aware tool affinity while keeping the v0.7.1 canonical v2 prompt
  byte-equivalent.

## DeepSeek V4 Flash evidence

Clean 20-task comparison:

- overall score: **0.720 → 0.805** (+0.085);
- total tokens: **206,006 → 196,207** (-4.76%);
- summed task latency: **1,524,756 ms → 1,289,722 ms** (-15.41%);
- provider requests: 22 → 22;
- timeouts / operational failures: 0 / 0 for both;
- v0.8 evidence, ledger, baseline-chain, and Primary-preservation rates: 100%.

Important: exact-CWE F1 and TP were unchanged (`0.526316`, 10 TP). The preregistered strict release gate therefore
**FAILED** two checks. This PR must remain Draft and must not be merged or tagged stable. Full provenance is in
`docs/v0.8-deepseek-release-evidence.md`.

## Database and security boundaries

The changes are additive to the v1.7 contract snapshot and do not introduce a new migration. Supplemental Java
evidence is bound to the run/step fences, unique tool invocation chain, immutable input manifest, stable audit unit,
rule bundle, canonical Finding/Evidence material, and persisted ArtifactStore digest. Ticket `max_tool_calls` is now
an actual Worker execution limit rather than an Admission-only assertion.

Raw provider receipts remain immutable. The deterministic claim gate only controls the published projection.
Source files remain untrusted data and cannot change policy, scope, budgets, or tool authority.

## Post-seal CI closure

- Clean-scan coverage evidence now survives the immutable Admission boundary only through verified `SUPPORTS`
  links; unlinked or content-drifted evidence remains rejected.
- Offline model policy is recorded as coverage/limitation state rather than a run error.
- Generic URL wrappers no longer become authoritative SSRF findings without an explicit untrusted origin, while
  `client_secret` now activates the redacted secret scanner.
- The synthetic dataset now uses a versioned public Finding taxonomy (`CWE-*`, retained unmapped native IDs, and
  explicit exclusion of import-only Bandit context events). Thresholds and the scorer were not weakened.

These changes happened after the frozen DeepSeek comparison and are not attributed to its score.

## Verification

- 1,056 non-integration tests passed (2 skipped); aggregate coverage: 87%.
- Canonical synthetic smoke: 40 cases x 3, precision/recall/safe convergence/Evidence/ledger all 100%, with zero
  provider requests and zero model cost.
- Mypy: 120 source files passed.
- Ruff lint/format and Bandit source scanning passed.
- Live DeepSeek V4 Flash gap-to-tool-to-Admission smoke passed.
- Staged secret scan: zero exact API-key or credential-literal matches.
- The formal score remains bound to the disclosed `dbb73c8` candidate commit.

## Known limitations / merge blockers

- Strict release gate failed exact-CWE gain and TP-growth checks.
- The 20-task comparison has one repetition; it is insufficient for a broad generalization claim.
- Docker was unavailable on the current Windows host, so Compose/rootless Runner E2E was not rerun.
- The evaluator covers the embedded Agent core rather than the full API/PostgreSQL/Runner deployment.

## Review decision

Keep this PR as **Draft RC**. Promote only after an independently frozen or preregistered repeated comparison shows
an actual exact-CWE gain without FP, safety, cost, or reliability regression.
