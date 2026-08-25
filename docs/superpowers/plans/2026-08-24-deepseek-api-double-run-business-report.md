# DeepSeek API Double-Run Business Reports Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Execute current and optimized SecMind evidence across 12 reverse-analysis cases twice through DeepSeek, producing 48 independent, sealed, mature network-security business reports and an API-only comparison site.

**Architecture:** Local PE/Speakeasy/CAPE code remains a read-only evidence collector. A slot planner creates the exact `arm × case × repeat` matrix, an API runner sends one sealed case packet per logical run, deterministic writers create per-run JSON/Markdown/HTML artifacts, and scoring occurs only after all 48 responses are sealed. The API-only renderer aggregates two independent repetitions and replaces the old mixed offline/API presentation after a deletion gate proves the new delivery is complete.

**Tech Stack:** Python 3.13, Pydantic v2, httpx, existing `QwenGateway` configured for DeepSeek, pytest/pytest-asyncio, Ruff, Mypy, self-contained HTML/CSS/JavaScript.

## Global Constraints

- The execution matrix is exactly `2 arms × 12 cases × 2 repeats = 48 logical runs`.
- Arms are exactly `current` and `optimized`; the historical `old` arm is absent from API-only reports.
- Repeat 1 and repeat 2 use the same prompt contract and sealed evidence but cannot read each other's output, score, path, or summary.
- Every logical run produces independent `request.json`, `response.json`, `receipt.json`, `report.json`, `report.md`, `report.html`, and `seal.json` artifacts.
- DeepSeek is the only model provider: `https://api.deepseek.com`, `deepseek-v4-flash`, thinking enabled, reasoning effort high, JSON-object structured output.
- Gold is unavailable to model execution and report generation; scoring reads gold only after all 48 run seals exist.
- A failed API run generates an explicit `unavailable` business report and never falls back to a local answer or another model.
- Hidden reasoning and credentials are never persisted; exact-key scanning must report zero deliverable/Git-visible matches.
- Local static/dynamic tooling is evidence collection only and cannot be presented as the final API conclusion.
- Old mixed offline/API presentation is deleted only after the 48-report deletion gate passes.
- Tests are written and observed failing before production code for each behavior change.

---

### Task 1: Business report schema and unavailable fallback

**Files:**
- Create: `src/secmind/reverse_api_business.py`
- Create: `tests/test_reverse_api_business.py`

**Interfaces:**
- Produces: `SecurityBusinessReport`, `BusinessFinding`, `HumanDecisionRecommendation`, `build_unavailable_business_report(...)`.
- Consumes: existing Pydantic conventions and evidence reference strings.

- [ ] **Step 1: Write the failing schema test**

```python
def test_business_report_requires_decision_content() -> None:
    with pytest.raises(ValidationError):
        SecurityBusinessReport.model_validate({"execution_status": "completed"})
```

- [ ] **Step 2: Run the schema test and verify RED**

Run: `.venv/bin/pytest -q tests/test_reverse_api_business.py::test_business_report_requires_decision_content`

Expected: collection/import failure because `SecurityBusinessReport` does not exist.

- [ ] **Step 3: Implement strict business report models**

```python
class HumanDecisionRecommendation(BaseModel):
    model_config = ConfigDict(extra="forbid")
    action: str = Field(min_length=1)
    decision_role: str = Field(min_length=1)
    priority: Literal["P0", "P1", "P2", "P3"]
    rationale: str = Field(min_length=1)
    expected_outcome: str = Field(min_length=1)


class SecurityBusinessReport(BaseModel):
    model_config = ConfigDict(extra="forbid")
    execution_status: Literal["completed", "partial", "unavailable"]
    executive_summary: str = Field(min_length=1)
    reverse_analysis: str = Field(min_length=1)
    findings: list[BusinessFinding]
    risk_assessment: RiskAssessment
    human_decision_recommendations: list[HumanDecisionRecommendation] = Field(min_length=1)
    next_steps: list[str] = Field(min_length=1)
    limitations: list[str]
    unknowns: list[str]
    evidence_refs: list[str]
```

- [ ] **Step 4: Add and test deterministic unavailable fallback**

Test that `build_unavailable_business_report` includes the case identity, API failure type, human impact, a P1 validation recommendation, no local facts promoted as conclusions, and no credential fields.

Run: `.venv/bin/pytest -q tests/test_reverse_api_business.py`

Expected: PASS.

- [ ] **Step 5: Commit Task 1**

```bash
git add src/secmind/reverse_api_business.py tests/test_reverse_api_business.py
git commit -m "feat: define reverse API business report contract"
```

### Task 2: Exact 48-slot planner and sealed evidence migration

**Files:**
- Create: `src/secmind/reverse_api_slots.py`
- Create: `tests/test_reverse_api_slots.py`
- Create at execution: `reverse_evaluation/evidence/deepseek-api-2026-08-24/{current,optimized}/predictions.json`
- Create at execution: matching `predictions.seal.json`

**Interfaces:**
- Consumes: `verify_prediction_seal`, public manifest, current/optimized sealed predictions.
- Produces: immutable `ApiRunSlot(arm, case_id, repeat_id, evidence_sha256, prompt_sha256)` and `plan_api_run_slots(...)`.

- [ ] **Step 1: Write failing matrix and independence tests**

```python
def test_planner_builds_exactly_48_unique_slots() -> None:
    slots = plan_api_run_slots(manifest, evidence_arms)
    assert len(slots) == 48
    assert len({slot.identity for slot in slots}) == 48
    assert {slot.arm for slot in slots} == {"current", "optimized"}
    assert {slot.repeat_id for slot in slots} == {1, 2}
```

Also assert that slot serialization contains no sibling response path, score path, gold path, or other-repeat identity.

- [ ] **Step 2: Run tests and verify RED**

Run: `.venv/bin/pytest -q tests/test_reverse_api_slots.py`

Expected: import failure for the missing slot planner.

- [ ] **Step 3: Implement slot planning and strict identity validation**

Reject non-current/optimized arms, suites other than the selected manifest suite, case order mismatch, duplicate case IDs, non-12 manifests, invalid seals, and matrices not equal to 48 slots.

- [ ] **Step 4: Add evidence migration helper and tests**

Implement content-preserving copies into the evidence directory; verify copied file SHA256 matches the original seal and use no gold path.

Run: `.venv/bin/pytest -q tests/test_reverse_api_slots.py`

Expected: PASS.

- [ ] **Step 5: Commit Task 2**

```bash
git add src/secmind/reverse_api_slots.py tests/test_reverse_api_slots.py
git commit -m "feat: plan independent DeepSeek reverse run slots"
```

### Task 3: Single-slot DeepSeek runner and per-run artifact writer

**Files:**
- Create: `src/secmind/reverse_api_runner.py`
- Create: `tests/test_reverse_api_runner.py`
- Modify: `src/secmind/reverse_live_evaluation.py`

**Interfaces:**
- Consumes: `ApiRunSlot`, `SecurityBusinessReport`, `Settings`, one sealed evidence case, optional `httpx.AsyncClient`.
- Produces: `run_api_slot(...) -> ApiSlotResult` and seven independent files per slot.

- [ ] **Step 1: Write a failing MockTransport API identity test**

Assert one slot makes one logical call to `api.deepseek.com`, uses `deepseek-v4-flash`, contains only that case, contains no gold or sibling-repeat content, and does not use the Qwen credential.

- [ ] **Step 2: Run test and verify RED**

Run: `.venv/bin/pytest -q tests/test_reverse_api_runner.py::test_single_slot_uses_only_its_case_and_deepseek_identity`

Expected: import failure for `run_api_slot`.

- [ ] **Step 3: Implement the structured one-case call**

Use a system prompt that requests no hidden reasoning and requires the business schema. Validate returned evidence refs against the slot's allowed evidence refs; an invalid ref makes the report partial and adds a limitation.

- [ ] **Step 4: Write failing artifact and repeat-isolation tests**

Assert each run writes `request.json`, `response.json`, `receipt.json`, `report.json`, `report.md`, `report.html`, and `seal.json`; run 2 inputs and outputs contain no run 1 response digest or report content.

- [ ] **Step 5: Implement deterministic artifact writes and seal**

Seal must bind suite, arm, case, repeat, request SHA256, response SHA256, receipt SHA256, and all three report SHA256 values. Request output stores only hashes and public prompt fields, never Authorization or the key.

- [ ] **Step 6: Write failing API-error fallback test and implement it**

Mock a provider failure, assert the slot still has seven artifacts and an unavailable report with decision impact/recommendation, while the receipt records attempts/error type.

Run: `.venv/bin/pytest -q tests/test_reverse_api_runner.py`

Expected: PASS.

- [ ] **Step 7: Commit Task 3**

```bash
git add src/secmind/reverse_api_runner.py src/secmind/reverse_live_evaluation.py tests/test_reverse_api_runner.py
git commit -m "feat: run and seal individual DeepSeek reverse reports"
```

### Task 4: Per-run mature JSON, Markdown, and self-contained HTML reports

**Files:**
- Create: `src/secmind/reverse_api_case_report.py`
- Create: `tests/test_reverse_api_case_report.py`
- Modify: `src/secmind/reverse_api_runner.py`

**Interfaces:**
- Consumes: validated `SecurityBusinessReport`, slot identity, receipt reference, source semantics.
- Produces: byte-stable `render_case_json`, `render_case_markdown`, and `render_case_html` outputs.

- [ ] **Step 1: Write failing cross-format content tests**

Assert all three formats contain task identity, management summary, reverse analysis, findings, risk, evidence, limitations, unknowns, human recommendations, priority, next steps, model receipt reference, and the static/emulated evidence boundary.

- [ ] **Step 2: Run tests and verify RED**

Run: `.venv/bin/pytest -q tests/test_reverse_api_case_report.py`

Expected: missing renderer import.

- [ ] **Step 3: Implement JSON and Markdown renderers**

Render from one validated object without model rewriting. Markdown must use Chinese business-security headings and identify `completed/partial/unavailable` prominently.

- [ ] **Step 4: Implement self-contained HTML renderer**

Use inline CSS only, semantic sections, printable layout, responsive grids, local table scrolling, evidence chips, severity and priority stamps, and no external URLs/resources.

- [ ] **Step 5: Add credential/hidden-reasoning rejection tests**

Reject keys named `authorization`, `api_key`, `reasoning_content`, `chain_of_thought`, or values matching the active secret before writing deliverables.

Run: `.venv/bin/pytest -q tests/test_reverse_api_case_report.py tests/test_reverse_api_runner.py`

Expected: PASS.

- [ ] **Step 6: Commit Task 4**

```bash
git add src/secmind/reverse_api_case_report.py src/secmind/reverse_api_runner.py tests/test_reverse_api_case_report.py tests/test_reverse_api_runner.py
git commit -m "feat: render per-run reverse business reports"
```

### Task 5: Post-seal scoring and repeat-stability aggregation

**Files:**
- Create: `src/secmind/reverse_api_score.py`
- Create: `tests/test_reverse_api_score.py`

**Interfaces:**
- Consumes: exact 48 sealed `report.json` artifacts and gold after sealing.
- Produces: `score_api_runs(...) -> (api_metrics, rows)` with per-slot, arm/repeat, stability, API mean comparison, usage, latency, retries, and cost.

- [ ] **Step 1: Write failing completeness and gold-order tests**

Assert scoring rejects 47 slots, 49 slots, duplicates, unsealed reports, identity mismatches, and any pre-seal gold access marker.

- [ ] **Step 2: Run tests and verify RED**

Run: `.venv/bin/pytest -q tests/test_reverse_api_score.py`

Expected: missing scorer import.

- [ ] **Step 3: Implement seal verification and per-slot scoring**

Reuse obligation semantics without accepting local/offline aggregate metrics. Compute behavior precision/recall/F1, exact-fact accuracy, evidence-ref coverage, completion/partial/unavailable, and safety.

- [ ] **Step 4: Write failing repeat-stability tests**

Assert status agreement, behavior Jaccard, exact-fact agreement, recommendation-priority agreement, mean/min/max and population standard deviation match hand-calculated fixtures.

- [ ] **Step 5: Implement repeat and arm aggregation**

Primary comparison is optimized two-repeat API mean versus current two-repeat API mean. Include receipt count, provider requests, Token, latency, retries, estimated CNY and model failure count.

Run: `.venv/bin/pytest -q tests/test_reverse_api_score.py`

Expected: PASS.

- [ ] **Step 6: Commit Task 5**

```bash
git add src/secmind/reverse_api_score.py tests/test_reverse_api_score.py
git commit -m "feat: score repeated DeepSeek reverse runs"
```

### Task 6: API-only overview renderer and deletion gate

**Files:**
- Create: `src/secmind/reverse_api_overview.py`
- Create: `tests/test_reverse_api_overview.py`
- Modify: `reverse_evaluation/README.md`
- Modify: `reverse_functional_report.md`
- Modify: `reverse_analysis_process_status_table.md`

**Interfaces:**
- Consumes: API metrics, 48 case reports/seals/receipts, manifest, exact-secret value only for in-memory scanning.
- Produces: API-only `index.html`, `index.md`, `api-metrics.json`, `api-case-results.csv`, `run-manifest.json`, copied report/receipt tree, and `DeletionGateReceipt`.

- [ ] **Step 1: Write failing API-only overview tests**

Assert overview contains current/optimized repeat 1/2 API metrics, stability, 48 report links, failures, recommendations summary, Token/cost, capability boundaries and network scope; assert it contains no `old` arm or offline score table.

- [ ] **Step 2: Run tests and verify RED**

Run: `.venv/bin/pytest -q tests/test_reverse_api_overview.py`

Expected: missing renderer import.

- [ ] **Step 3: Implement API-only renderer and artifact inventory**

Copy all per-run report formats and receipts, hash every artifact, embed only API aggregate truth, and render self-contained responsive HTML with filters for arm/repeat/status/case.

- [ ] **Step 4: Write failing deletion-gate tests**

Assert the gate fails closed unless there are exactly 48 identities, seven artifacts per slot, all seals verify, no duplicate slot, summary/CSV agree, reports are self-contained, exact-secret scan is zero, and the API comparison exists.

- [ ] **Step 5: Implement deletion receipt**

Return a signed-by-digest receipt listing verified counts and exact approved deletion targets. The deletion function accepts only those resolved targets and runs only after the receipt passes verification.

- [ ] **Step 6: Update documentation to API-only semantics**

Remove offline scores as final conclusions. Document tool evidence versus DeepSeek conclusions, two independent repeats, failures, stability, API network scope and per-run reports.

Run: `.venv/bin/pytest -q tests/test_reverse_api_overview.py`

Expected: PASS.

- [ ] **Step 7: Commit Task 6**

```bash
git add src/secmind/reverse_api_overview.py tests/test_reverse_api_overview.py reverse_evaluation/README.md reverse_functional_report.md reverse_analysis_process_status_table.md
git commit -m "feat: build API-only reverse audit overview"
```

### Task 7: Double-run CLI orchestration and resumability

**Files:**
- Create: `reverse_evaluation/api_double_run.py`
- Create: `tests/test_reverse_api_double_run.py`
- Modify: `.gitignore`

**Interfaces:**
- Consumes: manifest, two sealed evidence arms, `Settings`, output root, optional MockTransport dependency injection in library entry point.
- Produces: preflight, exact 48-run ledger, resumable execution, post-seal scoring and API-only overview.

- [ ] **Step 1: Write failing CLI preflight and ledger tests**

Assert preflight verifies DeepSeek identity/key without exposing it, writes 48 planned slots, reports zero model calls, and refuses a non-empty output slot unless its seal verifies.

- [ ] **Step 2: Run tests and verify RED**

Run: `.venv/bin/pytest -q tests/test_reverse_api_double_run.py`

Expected: missing CLI/library orchestration import.

- [ ] **Step 3: Implement preflight, run, score, render subcommands**

`run` executes slots sequentially by default for rate-limit safety, emits concise progress, resumes only verified completed slots, and never treats an unavailable report as a missing slot.

- [ ] **Step 4: Add end-to-end 48-call MockTransport test**

Assert exactly 48 independent requests, 48 report directories, 48 seals, two repeats per arm/case, no response cross-reference, post-seal gold access, correct aggregate metrics and API-only HTML.

- [ ] **Step 5: Run integration unit tests and static checks**

Run:

```bash
.venv/bin/pytest -q tests/test_reverse_api_business.py tests/test_reverse_api_slots.py tests/test_reverse_api_runner.py tests/test_reverse_api_case_report.py tests/test_reverse_api_score.py tests/test_reverse_api_overview.py tests/test_reverse_api_double_run.py
.venv/bin/ruff check src/secmind/reverse_api_*.py reverse_evaluation/api_double_run.py tests/test_reverse_api_*.py
.venv/bin/mypy src/secmind/reverse_api_*.py
```

Expected: PASS with no lint/type errors.

- [ ] **Step 6: Commit Task 7**

```bash
git add reverse_evaluation/api_double_run.py tests/test_reverse_api_double_run.py .gitignore
git commit -m "feat: orchestrate 48 DeepSeek reverse report runs"
```

### Task 8: Execute real DeepSeek matrix, score, render, and replace old presentation

**Files:**
- Generate: `reverse_evaluation/api_runs/2026-08-24/`
- Generate: `docs/reports/reverse-analysis-deepseek-api-2026-08-24/`
- Delete after gate: `docs/reports/reverse-analysis-audit-2026-08-24/`
- Delete after migration/gate: approved offline paths under `reverse_evaluation/results/audit-2026-08-24/`

**Interfaces:**
- Consumes: completed Task 7 CLI and local ignored `SECMIND_DEEPSEEK_API_KEY`.
- Produces: final 48-report API-only delivery and deletion receipt.

- [ ] **Step 1: Run no-network preflight**

Run the CLI `preflight` command and assert `ready=true`, `slot_count=48`, both evidence seals verified, official host/model fixed, gold not read and zero model calls.

- [ ] **Step 2: Execute 48 logical runs**

Run the CLI `run` command. Maintain progress updates at least every 60 seconds. Confirm each arm/case has repeat 1 and repeat 2 directories; internal provider retries stay within their logical slot.

- [ ] **Step 3: Verify slot/report/seal completeness before scoring**

Run the CLI `verify` command. Expected: 48 unique slots, 336 required per-slot files, 48 verified seals, zero sibling-repeat references and zero secret matches.

- [ ] **Step 4: Score and render**

Run `score` with gold only after Step 3 succeeds, then `render`. Confirm API means, repeat stability, failures, receipts, Token/latency/retries/cost and current/optimized comparison are present.

- [ ] **Step 5: Run deletion gate and replace old presentation**

After the receipt verifies, remove only the approved old mixed report and offline scoring paths. Preserve evidence, fixtures, gold, tools, user `.DS_Store`, and unrelated output.

- [ ] **Step 6: Commit Task 8 generated delivery**

```bash
git add reverse_evaluation/evidence reverse_evaluation/api_runs docs/reports/reverse-analysis-deepseek-api-2026-08-24 reverse_evaluation/README.md reverse_functional_report.md reverse_analysis_process_status_table.md
git add -u docs/reports/reverse-analysis-audit-2026-08-24 reverse_evaluation/results/audit-2026-08-24
git commit -m "report: publish repeated DeepSeek reverse analysis"
```

### Task 9: Final verification, browser QA, and security audit

**Files:**
- Verify all modified/generated files.

**Interfaces:**
- Consumes: final branch state.
- Produces: verification evidence and completion decision.

- [ ] **Step 1: Run focused and full tests**

Run all reverse API tests, then the complete non-integration suite with isolated non-DeepSeek test environment values.

- [ ] **Step 2: Run static checks**

Run `.venv/bin/ruff check .`, `.venv/bin/mypy src`, `.venv/bin/python -m compileall -q src reverse_evaluation`, and `git diff --check`.

- [ ] **Step 3: Run requirement-level audit**

Verify exact 48-slot identity, 48 JSON/Markdown/HTML business reports, 48 seals and receipts, no offline score table or old arm in final overview, all metrics bound to seals/gold, exact-secret leak count zero, and model API versus sample network scopes explicit.

- [ ] **Step 4: Browser QA**

Serve the API-only report locally and inspect 1280px and 390px layouts, table overflow, filters, all 48 report links, individual report sections, print readability, offline resource loading and console errors.

- [ ] **Step 5: Final whole-branch review and completion**

Request broad code review against the approved spec, fix all Critical/Important findings, rerun covering tests, then use the finishing-a-development-branch skill.
