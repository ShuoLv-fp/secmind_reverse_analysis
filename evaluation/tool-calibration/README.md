# Held-out tool calibration

`manifest-v3.json` and [V3-RELEASE.md](V3-RELEASE.md) are the fresh release
holdout. v3 is frozen, detached-signed, and hash-bound before execution. Its
dedicated platform private signer is process-only; the public trust root and
pre-run report binding are committed beside the freeze receipt.
The final signer readiness snapshot is [v3-platform-readiness-ready.json](v3-platform-readiness-ready.json);
the earlier fail-closed pre-signer capture remains
`v3-platform-readiness-blocked.json`.
The real rootless run has been replayed three times; see
[V3-RESULTS.md](V3-RESULTS.md). Attempt 3 passes the strict metrics and
release gate; attempts 1 and 2 remain historical failure evidence.
The v2 material below remains qualification-only and is not reused as v3
release evidence.

`manifest.json` is the v2 qualification split
(`secmind-heldout-tools-2026-08-v2`). It contains 80 original-authored CC0
fixtures and ten cases (five positive, five negative) per registered scanner.
It is not an untouched held-out release set: v2 was frozen after the v1
diagnostic run exposed two OSV semantics. The v1 failure and the exact v2
changes are recorded in `calibration-history.md`; no v2 metric is presented as
an unbiased final claim.

The registered gates are:

- `bandit_python_audit`, `python_taint_audit`, `secret_pattern_scan`,
  `java_semantic_sast`, `semgrep_sast`, `gitleaks_secret_scan`, and
  `osv_dependency_audit`: finding precision/recall;
- `syft_sbom`: component completeness and component accuracy over expected
  CycloneDX PURLs, not a CWE-finding gate.

All 80 v2 cases were executed through the independent rootless Docker runner.
The four external scanners use immutable image digests, fixed entrypoints,
read-only scanner assets, and no network access during scanning. Their image,
binary, reviewed-rule, and offline-database digests are recorded in
`external-images.json`; real-run evidence is in
`external-toolchain-blocker.json` (the historical execution blocker is
resolved). `observations.json` is the unsigned metric qualification seal.

`report.json` has complete real-tool metrics (all finding precision/recall and
Syft completeness/accuracy are 1.000) and is eligible only under the
metric/toolchain policy. `observations-strict.json` and `report-strict.json`
demonstrate the evaluator's Ed25519 and same-source gates over the same real
run, but their ephemeral qualification signer is not a platform-approved
ToolManifest/ToolResult trust root. They are therefore acceptance-test
material, not final P0-07 release evidence.

The final-policy replay must additionally pass
`--require-untouched-holdout`; `report-platform-strict-blocked.json` is the
checked-in fail-closed result for that policy and records the current blocker
set.

Any missing image, runner, database, or platform trust root remains fail-closed;
an unavailable scanner is never converted into a zero-finding pass.
