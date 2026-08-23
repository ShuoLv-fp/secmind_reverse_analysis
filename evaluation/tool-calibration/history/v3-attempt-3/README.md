# v3 attempt 3 (strict release replay)

This is the third real replay of the unchanged, detached-signed v3 release
holdout. The fixture bytes, expected labels, manifest model digest, and
platform trust root were not changed after freeze. Attempt 1 and attempt 2
remain retained as immutable historical failures.

The replay used the rootless Docker runner at `tcp://127.0.0.1:23760`, the
process-only v3 platform signer `ed25519-3bb6ac5c8bb43e3d`, and the fixed
external image `sha256:90a86e10c9c4fef32b2eab4af2ce3c2217ae853d25656b250436abf4ca59987c`.
All 80 cases completed as real builtin or external-image executions; no host
fake or synthetic zero-result observation was used.

Implementation-only fixes made before this replay were:

- Bandit B603 fixed-literal argv context suppression;
- Python taint recognition of chained `cursor().execute` SQL sinks;
- secret assignment prefixes, type annotations, comments, and runtime
  placeholders.

The observations file SHA-256 is
`5bbafa3937bccf403fef7980e652d418fa1a283fbbffb0180f584f4820a35a78` and the
report file SHA-256 is
`cccf1fbb6b35a5ce7f3d872ec152de99037671471763c1dd068e954a2b39ebc4`.
The observations model digest is
`3262fe60ce120b653cd71cf8700c92ac6f90426936b9e87b22e712a6459463be` and the
report model digest is
`08b0e456f3bee73e1f4f18be33e230d87ff0e759f91da8eb58a1d1bfcf306b74`.

All finding scanners report precision and recall `1.0`; Syft reports
component completeness and accuracy `1.0`. The strict report is
`release_eligible: true`, with no blockers. Its same-source double-report
gate has 80 records, one independent source, and `same_source_double_report:
true`; signed ToolResult assurance is bound to manifest digest
`fb872693846df996c44bf596b334cc34c63a1b77d63421fe911634746031a4d4` and
pre-run report-binding digest
`8f26827a663be1dd52ac9236a960f98ec10ca84d18cadf9024b66fef48af0df1`.
