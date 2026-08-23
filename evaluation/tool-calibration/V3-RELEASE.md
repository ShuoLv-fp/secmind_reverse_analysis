# P0-07 v3 release holdout

`manifest-v3.json` is a new release holdout, separate from the v1 diagnostic
and v2 qualification split. It contains 80 newly authored CC0 fixtures (ten
per registered tool) whose content hashes have zero intersection with the v2
fixture tree. The expected labels are committed per case, and the manifest
and fixture-tree digests were sealed before any scanner invocation.

The freeze receipt is `v3-freeze-receipt.json`. It records the UTC freeze time,
manifest file/model digests, fixture-tree digest, label commitment count, and
the approved platform public trust-root digest. The receipt is detached-signed
before execution by the dedicated v3 platform trust root. Its private key is
process-only and is never stored in this repository. The v2 evaluator key is
intentionally not accepted as a platform root.

The final process-only signer readiness is recorded in
`v3-platform-readiness-ready.json`; the pre-signer fail-closed capture remains
`v3-platform-readiness-blocked.json` for audit history.

`v3-tool-manifest-snapshot.json` records the eight platform `ToolManifest`
objects and their canonical digests, including the immutable external image
and rule/database bindings.

The v3 scanner run has now been executed three times through the existing
`SECMIND_TOOL_ASSURANCE_PRIVATE_KEY_FILE` path and rootless runner. The real
`ToolManifest`/`ToolResult` path signs each result with the v3 manifest digest
and pre-run report-binding digest. Admission's source/high-assurance gates and
the strict release metric gate pass on attempt 3. Attempt 1 and attempt 2 are
retained as historical failures; full evidence is in
[V3-RESULTS.md](V3-RESULTS.md) and the attempt history. If a v3 case fails,
the frozen fixture bytes and labels must remain unchanged; only scanner
implementation changes may be made before replaying the same manifest.

Attempt 3 was first observed eligible before the platform snapshot status was
sealed. That pre-seal run is retained separately under
`history/v3-attempt-3-preseal/`; the final sealed snapshot changed the bound
snapshot/report digest, so the same 80 cases were replayed and the final
receipt points only to `history/v3-attempt-3/`.

Current freeze values:

```text
dataset_id       secmind-heldout-tools-2026-08-v3
manifest_model   fb872693846df996c44bf596b334cc34c63a1b77d63421fe911634746031a4d4
fixture_tree     999a4bc8adc636ab0e602c6ba18a0e383195976888d9cee21278241792b8d0dc
platform key id  ed25519-3bb6ac5c8bb43e3d
report binding   8f26827a663be1dd52ac9236a960f98ec10ca84d18cadf9024b66fef48af0df1
```

The final report retains both the pre-run binding digest and the ordinary
metrics report digest; neither is a substitute for the other. Attempt 3 is
strict-release eligible (`release_eligible: true`, no blockers), while the
attempt-1 and attempt-2 failures remain available for audit.
