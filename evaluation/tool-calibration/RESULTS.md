# P0-07 held-out calibration result

Run date: 2026-08-17 (Asia/Shanghai)
Repository: `F:/BaiduSyncdisk/2026竞赛/2026-挑战杯/合并/v0.8.3`
Branch: `codex/v0.8.5`
Dataset: `secmind-heldout-tools-2026-08-v2` (qualification only)
Fixture tree digest: `084748bb0bfba0858c61428c0485f0bfc0fa7721f9d34e514069c6c389b337e4`

The evaluator executed all 80 v2 fixtures. The external 40 cases ran in the
dedicated rootless Docker daemon (`tcp://127.0.0.1:23760`) through the
immutable image allowlist; no host executable, mock result, or network lookup
was used.

| tool | cases | TP/components | FP | FN | precision/completeness | recall/accuracy |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `bandit_python_audit` | 10 | 5 | 0 | 0 | 1.000 | 1.000 |
| `python_taint_audit` | 10 | 5 | 0 | 0 | 1.000 | 1.000 |
| `secret_pattern_scan` | 10 | 5 | 0 | 0 | 1.000 | 1.000 |
| `java_semantic_sast` | 10 | 5 | 0 | 0 | 1.000 | 1.000 |
| `semgrep_sast` | 10 | 5 | 0 | 0 | 1.000 | 1.000 |
| `gitleaks_secret_scan` | 10 | 5 | 0 | 0 | 1.000 | 1.000 |
| `osv_dependency_audit` | 10 | 5 | 0 | 0 | 1.000 | 1.000 |
| `syft_sbom` | 10 | 7 | 0 | 0 | 1.000 | 1.000 |

For Syft, the last two columns are component completeness and component
accuracy, not finding precision/recall. Every observation has complete parse
and evidence flags; all external rows have `execution_source=external_image`.

Sealed qualification digests:

```text
manifest       cf172c6d2c8982df3e758cdb1adf0fa795dfdc8bbd6718f3033a1ad10bac92a8
observations   21724d66f18e91fdd80c30ac9cfc295fd4d35c0c4365258100ed61482a14f719
report         cb320732ff3a3731d86513bc87c0c268425dfb4fe1fb4e41020dbb981453b43a
strict obs     7b416d8064f8b16273cbf231a7e7561cf37ccdb69f199775fb5a458ff524dd81
strict report  3b5e307ddd1163e40fbeda60b63718f20bc2dcc3cee004b6eb85ad754be0e9e3
platform gate  f29caaf5a8d871de74392b06f3abfc6741594741730a52449f74aaa912f95c0d (blocked)
```

The strict evaluator acceptance test reports
`same_source_double_report=true`, `report_count=80`, and
`independent_source_count=1`; its internal high-assurance gate is admitted.
However, the key is a temporary qualification signer and is not a platform
approved ToolManifest/ToolResult trust root. Therefore the final P0-07
release status remains **blocked** until a platform signer and a genuinely
untouched held-out release set are supplied.

Audit history: the v1 diagnostic had OSV precision/recall 0.8/0.8 because the
current offline DB treated `requests==2.32.5` as vulnerable and the bare npm
`package.json` yielded no result under `--no-resolve`. v2 changed only those
fixtures to a lockfile and versions justified by the pinned DB; this is why v2
is qualification material rather than an unbiased release holdout.
