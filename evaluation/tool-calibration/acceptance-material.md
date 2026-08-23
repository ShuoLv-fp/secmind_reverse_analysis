# P0-07 release-gate acceptance material

The evaluator has two separate gates:

1. `report.json` checks the frozen-case metrics, parse/evidence completeness,
   and complete real execution plane.
2. `report-strict.json` exercises Ed25519 contract verification, calibrated
   manifest/report bindings, and the same-source double-report rule.

The strict qualification run records 80 report IDs from one source, so
`independent_source_count=1` and `same_source_double_report=true` are explicit.
Each contract was generated only after its corresponding real built-in or
rootless external invocation and was verified against the local public key.

This does not close the production gate. The qualification private key was
ephemeral and is not a platform-approved signer; the committed public key is
only a reproducibility root for this acceptance test. The platform's
`ToolManifest`/`ToolResult` assurance lineage must supply the operator trust
root, calibrated claim, and manifest/report binding before Admission may accept
the result. The v2 fixture set is also post-diagnostic qualification material,
not a fresh untouched held-out release set. Consequently P0-07 remains blocked
for final publication even though the metric and evaluator acceptance gates
are green.

The final-policy replay is preserved as `report-platform-strict-blocked.json`;
it includes `qualification_only_manifest`, missing platform signer/calibration
lineage, and the independent-source gate failures.

Syft is admitted through component completeness/accuracy, while OSV is
evaluated with precision/recall against the pinned offline DB. All external
observations are real `external_image` rows; unavailable execution remains
fail-closed and cannot become a zero-finding pass.

The separate v3 release holdout supersedes this qualification-only material
for P0-07 publication. Its final sealed platform run is documented in
`V3-RESULTS.md` and `v3-platform-run-receipt.json`; attempt 3 has
`release_eligible: true`, all 80 real observations, the approved platform
signer, and the final manifest/report binding.
