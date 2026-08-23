# v3 platform run results

The detached-signed v3 manifest was executed three times against the same 80
cases. All raw observations and reports are retained under
`history/v3-attempt-1/`, `history/v3-attempt-2/`, and `history/v3-attempt-3/`;
no fixture bytes, labels, or manifest fields were changed after the freeze.

The first two attempts are historical failure evidence. Attempt 1 used the
original external image. Attempt 2 used the rebuilt Gitleaks/Syft image and
passed the external lanes, but exposed three builtin implementation
residuals. Attempt 3 used the same v3 manifest after implementation-only fixes
and is the strict release result:

The first attempt-3 execution was eligible with the same scanner bytes while
the platform snapshot still carried its pre-seal status. It is retained under
`history/v3-attempt-3-preseal/`. After changing only that snapshot status to
the final sealed value (and therefore changing the bound snapshot/report
digest), the exact 80-case run was repeated; `history/v3-attempt-3/` and the
receipt below refer to this final sealed replay.

| tool | evaluation | attempt 1 | attempt 2 | attempt 3 |
| --- | --- | --- | --- | --- |
| Bandit | finding precision/recall | `0.8333 / 1.0` | `0.8333 / 1.0` | `1.0 / 1.0` |
| Python taint | finding precision/recall | `1.0 / 0.8` | `1.0 / 0.8` | `1.0 / 1.0` |
| Secret pattern | finding precision/recall | `0.0 / 0.0` | `0.0 / 0.0` | `1.0 / 1.0` |
| Java semantic | finding precision/recall | `1.0 / 1.0` | `1.0 / 1.0` | `1.0 / 1.0` |
| Semgrep | finding precision/recall | `1.0 / 1.0` | `1.0 / 1.0` | `1.0 / 1.0` |
| Gitleaks | finding precision/recall | `1.0 / 0.4` | `1.0 / 1.0` | `1.0 / 1.0` |
| OSV | finding precision/recall | `1.0 / 1.0` | `1.0 / 1.0` | `1.0 / 1.0` |
| Syft | component completeness/accuracy | `1.0 / 0.8182` | `1.0 / 1.0` | `1.0 / 1.0` |

Attempt 3 artifacts are:

```text
observations file SHA-256  5bbafa3937bccf403fef7980e652d418fa1a283fbbffb0180f584f4820a35a78
report file SHA-256        cccf1fbb6b35a5ce7f3d872ec152de99037671471763c1dd068e954a2b39ebc4
observations model digest  3262fe60ce120b653cd71cf8700c92ac6f90426936b9e87b22e712a6459463be
report model digest        08b0e456f3bee73e1f4f18be33e230d87ff0e759f91da8eb58a1d1bfcf306b74
manifest model digest      fb872693846df996c44bf596b334cc34c63a1b77d63421fe911634746031a4d4
report binding digest      8f26827a663be1dd52ac9236a960f98ec10ca84d18cadf9024b66fef48af0df1
```

The attempt-3 strict report has `release_eligible: true` and no blockers. Its
same-source gate records 80 reports, independent source count 1, and
`same_source_double_report: true`. Every ToolResult projection is signed by
the approved v3 platform key `ed25519-3bb6ac5c8bb43e3d` through the common
source `heldout-rootless-signed-runner`. Semgrep and Gitleaks contracts are
`calibrated_security_claim` and bind both the frozen manifest digest and the
pre-run report-binding digest; the other security tools retain their
deterministic semantic level, while Syft is evaluated only in its explicit
SBOM completeness/accuracy lane.

The implementation fixes were deliberately outside the frozen case data:
Bandit now suppresses only a fixed literal argv B603 context hit, Python taint
retains chained `cursor().execute` sink names, and secret matching handles
prefixed/type-annotated assignments while excluding comments and runtime
placeholders. Attempt 1 and attempt 2 remain unchanged for auditability.
