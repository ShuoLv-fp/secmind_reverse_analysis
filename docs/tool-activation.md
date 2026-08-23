# Tool activation and coverage

SecMind treats tool activity as evidence coverage, not as a call-count target.
Every code-audit run now exposes a `report.coverage.tool_routing` object with:

- `eligible`: healthy tools applicable to the scenario and detected languages;
- `planned`: eligible tools authorized by the signed Skill and plan contract;
- `executed`, `succeeded`, `failed`: observed Broker executions;
- `unavailable`: registered tools without an approved runnable configuration;
- `skipped`: a stable reason for every tool not selected;
- `actual_tool_calls`: physical calls, including bounded retries.

## Execution policy

1. `project_inventory` is language-agnostic and runs for every code-audit input.
2. Quick audits still run Inventory, applicable SAST, and redacted secret scanning.
3. Balanced/deep audits split multiple healthy scanners into independent DAG
   steps. Bandit and Semgrep, or Secret Pattern and Gitleaks, therefore run in
   parallel instead of behaving as success-only fallbacks.
4. A missing signed Skill removes only the affected step and its dependants. It
   cannot erase unrelated safe tool work or the Canonical Primary report.
5. Tools that are unavailable, language-incompatible, over budget, or outside
   the scenario are never called merely to increase activity.

## Enabling external scanners

The embedded development runtime always provides Inventory, Bandit, and the
fully redacted deterministic secret scanner. Semgrep, Gitleaks, Syft, and OSV
remain unavailable until the sandbox runner and immutable images are configured:

```text
SECMIND_SANDBOX_RUNNER_URL=http://sandbox-runner:8080
SECMIND_SANDBOX_SEMGREP_IMAGE=<repository>@sha256:<digest>
SECMIND_SANDBOX_GITLEAKS_IMAGE=<repository>@sha256:<digest>
SECMIND_SANDBOX_SYFT_IMAGE=<repository>@sha256:<digest>
SECMIND_SANDBOX_OSV_IMAGE=<repository>@sha256:<digest>
```

Tags such as `latest` are intentionally rejected. In production/competition,
readiness fails if required images, the runner, or capability-ticket authority
are missing. The API never falls back to an ungoverned host subprocess.

## Release gate

For each fixed evaluation case, assert both outcome quality and routing:

- every `eligible` tool is either `executed` or has a typed skip reason;
- every `executed` tool has a Broker invocation and execution-coverage evidence;
- tool findings enter the report only as Verifier-approved deltas;
- Primary-only versus tools-on scoring measures net gain, not raw activity.

## Tool gain admission

Calling a scanner is coverage, not permission to publish every alert. Before
correlation, `ToolGainGate` deterministically classifies optional findings:

- the same CWE within a bounded source location corroborates the Primary and
  does not create a duplicate finding;
- a related CWE at the same location may be retained as a label-correction
  candidate (for example CWE-94 versus CWE-95);
- a new finding requires either the existing v0.7 semantic GainGate decision
  or an allowlisted high-specificity source-to-sink proof;
- if a live Primary degrades, agreement from two independent tools provides a
  bounded non-empty fallback;
- all other scanner alerts remain quarantined and are counted in
  `report.coverage.tool_gain_gate` instead of entering the answer.

The first high-specificity Python rule proves `request.POST` data flowing
through SQL construction into Django `Model.objects.raw()`. Ordinary pattern
matches and import blacklists never receive this authority.

For small focused inputs (at most 16 KiB), a semantically proven command flow
may also rescue an empty Primary result. This exception is intentionally not
available to large repositories, where a single scanner finding is more likely
to be an incomplete fragment than a scoreable conclusion.
