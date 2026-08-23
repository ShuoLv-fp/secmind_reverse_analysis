# v3 attempt 1 (preserved failure)

This is the first real rootless run of the frozen v3 manifest. It used the
dedicated process-only platform signer (`ed25519-3bb6ac5c8bb43e3d`), the
platform ToolManifest/ToolResult adapters, and the immutable runner at
`tcp://127.0.0.1:23760`. The manifest and all fixture bytes were unchanged.

The run was intentionally not edited after execution. The observations file
SHA-256 is
`f65c1aebae32847149fa2e2892d8af7a05663a3cd3849128ae50b54f1ab1ee4e`, and
the report file SHA-256 is
`5262df2e64738b46cde0a7af97848725dbdfefbead29ece2f4163a15d3d29089`.

Observed metric residuals:

- Bandit: precision `5/6=0.833`; `bandit-negative-argv.py` was reported as
  CWE-78 despite `shell=False`.
- Python taint: recall `4/5=0.8`; the concatenated SQL fixture was not emitted.
- Secret pattern: precision/recall `0`; the fixture key prefixes were not
  accepted while a comment and placeholder were reported.
- Gitleaks: recall `2/5=0.4`; the default immutable rule bundle missed AWS,
  GitHub-token, and password fixtures.
- Syft: completeness `1.0`, accuracy `0.818`; the Java project component was
  included as an application component in both positive and negative cases.

The strict gate therefore returned false. This history is immutable evidence
of the first run; subsequent work may change scanner implementation or
platform policy only and must replay this same manifest. No v3 fixture or
label was changed.
