# Changelog

## Reverse-analysis API reliability optimization - 2026-08-25 (v3)

### Added

- `MODEL_GATEWAY_ERROR` (provider transport failure) added to the retryable
  output-integrity set in `run_api_slot`, with a bounded exponential backoff
  (5s -> 30s) between runner attempts so a short provider outage window can
  pass instead of hammering the API with back-to-back calls.
- `max_output_attempts` raised 3 -> 4 in the 48-slot double-run entrypoint
  (`api_double_run.py`), giving each slot up to 4 runner attempts, each with
  up to 3 HTTP-level retries in the gateway transport.
- Two new gateway-retry tests covering the "retry until success" and
  "attempts exhausted -> merged unavailable receipt" paths.
- Sealed v3 48-slot delivery at
  `docs/reports/reverse-analysis-deepseek-api-2026-08-25-v3/index.html`,
  finalized through the full deletion-gate lifecycle (public gate, quarantine
  rebind, finalization receipt, 336-artifact verify, exact-secret scan).

### Fixed

- Root cause of the v2 MODEL_GATEWAY_ERROR cluster diagnosed as a transient
  DeepSeek API outage window (all 5s fixed-timeout attempts, timeline-confirmed
  failure cluster, 7/7 slot replays and 5/5 single-slot replays succeeding
  afterwards); transport failures are now retried with backoff instead of
  failing the slot.
- Three v2 ORCHESTRATION_SLOT_FAILURE cases confirmed transient via replay
  (all re-ran normally); no special handling required beyond the stronger
  attempt budget.

### Validation

- v3 run: 48/48 slots produced real output (40 completed + 8 partial),
  0 unavailable from transport/orchestration failures, 0 model failures,
  48 paid model calls, no retries needed on a healthy API.
- The only 4 unavailable slots are `current`-arm dynamic-token cases where the
  model honestly declares the dynamic behavior unprovable from static-only
  evidence (persistent across v1/v2/v3); `optimized` arm succeeded on all 24
  dynamic slots, and every score metric improved (behavior F1 0.487 -> 0.807,
  exact-fact accuracy 0.469 -> 0.844, macro obligation 0.708 -> 0.931).
- Full test suite green (PostgreSQL integration tests require
  `SECMIND_TEST_DATABASE_URL` and are skipped without it).

## Reverse-analysis API delivery - 2026-08-25

### Added

- Sealed 48-slot DeepSeek API double-repeat run (current/optimized × 12 cases ×
  2 repeats) with per-slot `request/response/receipt/report/seal` seven-artifact
  sets, plus a post-seal `deepseek_api_score` publication.
- Self-contained Chinese overview HTML at
  `docs/reports/reverse-analysis-deepseek-api-2026-08-25/index.html`: summary
  cards, optimized-minus-current comparison bars, four-lane metric table,
  repeat-stability table, filterable 12-case × 4-lane evidence ledger, failure
  list and cross-slot human-decision recommendations.
- Delivery completed through the full deletion-gate lifecycle: private/public
  gate receipts bound to the new delivery tree, workspace quarantine receipt
  rebound to the new gate, and a `quarantine-finalization-receipt.json` written
  after full `_verify_delivery` (336 artifacts, HTML policy, exact-secret scan).

### Fixed

- Second-generation delivery now correctly handles a persistent workspace
  quarantine locator by rebinding it to its own gate instead of re-verifying
  against the previous gate's private binding.
- Removed the render-time deadlock where a new delivery could not carry a
  finalization receipt before its own gate existed.

### Validation

- 48/48 slots sealed, 336 artifacts, 48 seals, 0 exact-secret matches, 0
  sibling references; scoring receipt and full delivery verification pass.

## 0.8.7 - 2026-08-18

### Added

- Added a bounded, read-only PHP workflow analyzer for client-controlled
  verification-stage bypasses and password changes without current-credential
  reauthentication. Findings carry exact source lines, immutable input hashes,
  rule-bundle digests, and closed source-to-sink evidence.
- Added deterministic, source-bound rescue rules for caller-controlled Python
  PRNG seeds, Java LDAP filter construction and sensitive authentication
  logging, and PHP MD5/SHA-1 password persistence. These candidates still pass
  ToolBroker, correlation, verifier, CAS, and terminal Admission boundaries.

### Fixed

- Recognize natural code-audit requests such as “audit the PHP source” without
  misclassifying plain extraction tasks or the `repo` substring in `report`.
- Route the new analyzer through the existing signed-skill, ToolBroker,
  correlation, verification, and terminal admission boundaries.
- Require a successful deterministic execution receipt before workflow
  coverage can close a gap; a model-authored CWE label cannot suppress the
  scanner that would independently verify it.
- Correlate related workflow taxonomies against the closest manifest-bound
  Primary claim before admission, while preserving the immutable provider
  receipt and the corrected public finding as separate records.
- Preserve evaluator-safe diagnostics for deterministic Primary skipping and
  keep all authorization, manifest, CAS, closure, and verified-support checks
  fail-closed.
- Keep a provider-admitted, UI-masking-only credential exposure hypothesis in
  the immutable receipt but out of the public findings when unauthorized
  disclosure explicitly depends on an unsupplied renderer or access boundary.
- Compile a Java semantic-coverage gap whenever high-affinity Java code has no
  successful semantic scanner receipt, so a completed Primary answer cannot
  suppress bounded independent verification.
- Bound only transient-infrastructure fallback prompts to deterministic UTF-8
  head/tail slices. Healthy Primary requests remain unchanged, while a failed
  large request can no longer consume the entire input budget again before its
  recovery request reaches the provider.
- Preserve server-namespaced evidence identities and UUID-prefixed upload
  basenames across the public scrubber without relaxing credential, host-path,
  traversal, or untyped artifact-reference redaction. This prevents unrelated
  Bandit, Semgrep, and coverage evidence from collapsing to one redacted ID.

### Validation

- Ruff, Mypy, architecture budgets, 1,860 passing non-integration tests,
  PostgreSQL 16 integration, and rootless Runner checks pass.
- Combined coverage is 86.168%, branch coverage is 76.577%, and executable
  changed-line coverage is 93.672%; all remain above the retained gates.
- Matched GPT-5.6 Terra Full60 qualification is an immutable external release
  gate. It must exceed the pinned v0.8.5 Terra RC2 score of `81.4999` before
  this branch is presented as the qualified release.

## 0.8.6 - 2026-08-18

### Fixed

- Unified terminal status around one sealed obligation set so optional tools,
  assurance improvements, and explicit evidence gaps no longer make every run
  `PARTIAL`; missing or tampered Primary policy receipts remain fail-closed.
- Preserved typed non-code answers, source-bound evidence, process provenance,
  and deterministic final-validation receipts through the Test3 projection.
- Added bounded recovery for Primary projection failures and lowercase Git LFS
  pointers, plus evidence-bound WinRM/RDP log correlation fallbacks.
- Closed mixed-case, acronym, and punctuation-heavy credential redaction gaps.

### Changed

- Split oversized orchestration, canonical evidence, and Test3 projection logic
  into focused helpers without changing public contracts or graph topology.
- Raised the default model read-idle allowance while retaining independent
  connect, pool, write, stream-total, task-total, and recovery budgets.

### Validation

- Ruff, Mypy (218 source files), architecture budgets, package builds, 1,769
  passing plus three skipped non-integration tests, and five PostgreSQL 16
  integration tests pass.
- Combined coverage is 85.800% (statements 89.029%, branches 75.888%),
  remaining above the 85% project gate.
- Matched Terra release qualification is stored as an immutable external
  evaluation artifact after the pinned candidate run, so recording the result
  cannot change the Git SHA that was evaluated.

## 0.8.5 - 2026-08-17

### Added

- A single sealed task/obligation contract, versioned typed answer revisions,
  bounded EIRS feedback, and domain-specific controlled retrieval.
- Stage-aware model deadlines and recovery reserves, scoped circuit breakers,
  recoverable outbox projection, persistent quarantine capsules, and release identity.
- A frozen 80-case tool holdout executed through the real rootless
  ToolManifest/ToolResult path with signed assurance receipts.

### Changed

- The orchestrator, model gateway, and broker were split into focused collaborators;
  the public modules remain compatibility façades.
- Tool candidates are correlated before admission and invalid records are isolated
  per Finding instead of failing an otherwise valid scanner batch.
- Adaptive Prompt optimization remains shadow unless a preregistered paired release
  receipt proves positive gain.

### Validation

- 1,650 tests, zero failures/errors; combined coverage 85.807% and branch coverage
  75.658%, both above the retained v0.8.4 engineering floors.
- Ruff, Mypy, architecture, Alembic, PostgreSQL, rootless Runner, clean-wheel and
  tool-calibration gates pass.
- The clean-identity GPT-5.6 Luna release score is recorded separately in
  docs/v0.8.5-release-evidence.md after the fixed candidate run.

## 0.8.4 - 2026-08-17

### Added

- An immutable `ResolvedTaskContract`, domain-discriminated answers, versioned
  answer revisions, obligation-based completion, and source-bound typed evidence.
- Bounded deterministic recovery for evidence gaps, exact PCAP/EVTX/log answers,
  provider failures, and one distinct fallback attempt.
- Reproducible release identity, prompt lineage, attempt diagnostics, semantic
  candidate correlation, and auditable runner resource cleanup.

### Changed

- Public finding coordinates now bind unique quoted excerpts to immutable source
  lines while preserving the provider's raw coordinates in its receipt.
- Test3 projection preserves native status and field provenance; it no longer
  upgrades partial results or drops domain-specific answer fields.
- Architecture budgets prevent the main orchestration, model, and broker hot spots
  from growing while collaborators are extracted incrementally.

### Validation

- Final DeepSeek V4 Flash Full60: `79.7863`, versus the comparable v0.8.3
  `75.7968` (`+3.9895`), with 47/54 correct, 60/60 candidate results, and no
  candidate crash or recovery-required outcome.
- Provider requests fell from 70 to 61 and model tokens from 2,644,172 to
  1,767,238 while tool calls increased from 22 to 32.
- Full pytest, Ruff, Mypy, architecture budget, wheel, and sdist gates passed.

## 0.8.3 - 2026-08-16

### Added

- A typed, read-only run-session projection for operator workbenches, with a
  bounded consistency check, state/lease/event vector digest, ETag, and explicit
  continuation actions.

### Fixed

- `RECOVERY_REQUIRED` now takes priority over a waiting Coordinator queue in
  session guidance. Tool progress distinguishes observed, successful,
  integrated, verified, and admitted evidence instead of treating any
  observation as an integrated result.

### Compatibility

- The session endpoint is additive to public Schema `1.7`; it does not change
  orchestration, model selection, tool execution, checkpoints, or report
  admission.

## 0.8.2 - 2026-08-10

### Added

- Exact Direct Anchor preservation with an append-only candidate lane, semantic cross-tool correlation,
  typed delta adjudication, and separately sealed anchor/enhanced reports.
- Provider-attempt diagnostics and reproducible v0.8.1/v0.8.2 evaluation contracts.

### Changed

- Primary model calls use phase-aware timeouts and bounded, genuinely distinct fallback profiles.
- Deterministic tool rescue, prompt/skill influence, evidence projection, and evaluation provenance are
  release-gated against the 29-item v0.8.1 regression analysis.

### Validation

- A controlled DeepSeek V4 Flash comparison on 22 code-audit tasks × 2 rounds raised mean capability from
  55.6439 to 80.6487 (+25.0047 points, +44.94% relative), while three-request/zero-token failures fell from
  17 to 0. The paired full-suite bootstrap interval was positive (`[1.5432, 8.4494]`), but both arms require
  a preregistered third stability round and the baseline was not a Direct-model control.
- A real Bridge 1.2.0 report was sealed and replay-verified with complete Finding/Evidence path and SHA binding.

## 0.8.1 - 2026-08-08

### Added

- Team-fusion full evaluation profile with reviewed adaptive prompts, source triage, signed skill routing,
  bounded forensic parsers, governed offline knowledge fallback, and reviewed Semgrep candidate execution.
- Evaluation Bridge 1.1 path canonicalization so isolated upload paths map back to the public input manifest.

### Changed

- The independent full-fusion candidate is now identified as `v0.8.1`, avoiding collision with the frozen
  upstream `v0.8.0` baseline while retaining public Schema `1.7` compatibility.

## 0.8.0 - 2026-07-31

### Added

- Immutable Primary response receipts, baseline admission records, and published baseline projections.
- A single sealed admission snapshot for terminal report projection.
- Typed, bounded evidence-gap tickets and read-only `/evidence-gaps` and `/admission` run APIs.
- Canonical Primary PromptArtifact lineage while preserving the fixed v0.7.1 provider request.

### Changed

- Python package version is now `0.8.0`; the additive public contract version is `1.7`.
- Canonical Primary v3 now keeps reusable repository evidence ahead of per-task fields for DeepSeek prefix caching;
  no source, contract field, output field, reasoning setting, or output budget was removed.
- Provider cache-hit/cache-miss tokens are now carried through durable receipts, settlements, coordinator records,
  public run usage, and Prometheus metrics.
- Optional post-Primary work is constrained to evidence-gap patches and cannot silently replace the baseline.
- Public code-audit labels now follow a versioned canonical Finding taxonomy; Bandit import/context events remain
  native evidence metadata instead of being counted as separate vulnerabilities.
- Offline Primary disablement is a declared limitation rather than a run error, clean audits retain verified
  coverage evidence, SSRF publication requires an explicit untrusted origin, and `client_secret` activates the
  redacted secret scanner.

### Validation status

- An isolated real `deepseek-v4-flash` A/B raised input cache hit rate from `24.68%` to `46.80%` and reduced
  cache-miss input tokens by `28.49%`; the third same-repository request reached `96.50%` hit rate. The task-aware
  quality smoke passed without reducing model settings. See `docs/v0.8-deepseek-cache-evidence.md`.
- A clean, sealed 20-task DeepSeek V4 Flash comparison improved the primary benchmark score from `0.720` to
  `0.805`, with zero timeout or operational failures. Provider requests stayed at 22, total tokens fell from
  206,006 to 196,207, and summed task latency fell from 1,524,756 ms to 1,289,722 ms.
- Exact-CWE F1 and true positives did not improve (`0.526316`, 10 TP for both arms). The preregistered strict
  release gate therefore remains failed. v0.8 is an RC/Draft candidate and must not be merged or tagged stable
  until an independent confirmation run clears that gate.
- Full provenance and limitations are recorded in `docs/v0.8-deepseek-release-evidence.md`.
- The separate offline regression smoke completed 40 cases x 3 with 100% precision, recall, safe convergence,
  Finding-to-Evidence completeness, and ledger verification, with zero provider requests/cost. This does not
  replace the failed DeepSeek exact-CWE release gate.

## 0.7.1

- Preserved as the clean comparison baseline and public Schema `1.6` compatibility line.
