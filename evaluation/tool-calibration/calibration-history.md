# P0-07 calibration audit history

## v1 diagnostic

`secmind-heldout-tools-2026-08-v1` was the original frozen split. Its first
external-tool execution exposed two OSV mismatches: the positive lodash
`package.json` produced no package result under the pinned `--no-resolve` mode,
and the negative `requests==2.32.5` was reported by the then-current offline
database. The resulting OSV precision and recall were both 0.8. The v1
execution-plane blocker report also records the earlier unavailable-image
state (`ac6e23bcfc2bbc3e507b5fac62a3a051d49460d7033b59ce5912dbcca6b0f6cd`
manifest model digest and `e7309dd158defc398064db7c7ed765c56a14b94712257aed20c6bf2d4d635747`
diagnostic report digest for the unavailable-plane seal).

## v2 qualification correction

The following changes were made after that diagnostic and are deliberately
not described as untouched held-out material:

- npm positive/negative lodash inputs became lockfile-v3 documents at 4.17.4
  and 4.18.0, respectively, because the scanner's offline no-resolve path
  consumes lockfiles; and
- the requests negative moved from 2.32.5 to 2.33.0 because the pinned DB
  records the former as affected and the latter as fixed.

The v2 manifest binds these bytes and the qualification report records real
rootless executions. Its 1.0 metrics are useful for adapter/toolchain
qualification, but they are not an unbiased final release claim.

## Remaining release conditions

The strict evaluator demonstration uses real Ed25519 signatures and proves
the `same_source_double_report`/`independent_source_count=1` mechanics. Its
temporary signer is not the platform-approved trust root, and its contracts
are evaluator-level acceptance records rather than the platform's signed
`ToolManifest`/`ToolResult` lineage. Final P0-07 publication therefore still
requires both an independently authored untouched holdout and the platform
signer's calibrated assurance receipt.
