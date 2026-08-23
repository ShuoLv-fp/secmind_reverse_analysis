# SecMind v0.6.0-rc.1 QA Evidence

This pack contains machine-readable local release-candidate evidence. It is kept
separate from the immutable v0.5 baseline pack.

- `coverage-v06.json`: full offline/non-integration combined statement and branch coverage.
- `evaluation-smoke-v06.json`: 40-case, three-repetition deterministic smoke evaluation.
- `manifest.json`: evidence hashes, observed results, and release limitations.

The pack does not claim Linux rootless-runner, PostgreSQL crash-injection, real
tool-image, or ground-truth benchmark acceptance. No live model credentials were
configured and provider request/cost counters remained zero.
