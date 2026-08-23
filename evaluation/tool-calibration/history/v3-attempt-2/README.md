# v3 attempt 2 (external adapter replay)

This replay used the unchanged v3 manifest and fixtures, the same process-only
platform signer, and rootless Docker. The unified external image changed from
the attempt-1 image only because the owned Gitleaks/Syft adapters were fixed;
the new immutable image is
`sha256:90a86e10c9c4fef32b2eab4af2ce3c2217ae853d25656b250436abf4ca59987c`.

The signed observations file SHA-256 is
`0ea60e91802b1017f6f8f234521383e029879378d085b0508c077e3b8651836e`, and the
report file SHA-256 is
`7cfb7a732d17808fc8d4f5c77a1ec5bdb1139aab6974089b564b2e2231134dfa`.
The report model digest is
`cb9a56aeee0ced73fa792b5fe8459cca7200c5d16535ff1c25b409d687da4b4a`.

Gitleaks and Syft now pass their release-specific gates. The current release
blockers are only the unchanged built-in-tool residuals recorded in
`V3-RESULTS.md`; this attempt is not represented as eligible.
