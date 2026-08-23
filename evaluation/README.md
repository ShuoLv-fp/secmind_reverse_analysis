# SecMind 评测分级

评测报告必须先说明“运行了什么”，再给指标。仓库当前提供两个互不等价的 profile。

## Synthetic smoke（当前 CI 默认）

```powershell
uv run python scripts/evaluate.py `
  --profile synthetic-smoke `
  --cases evaluation/cases.json `
  --repetitions 3 `
  --output evaluation-smoke.json
```

`evaluation/cases.json` 是 40 个内联、单文件 Python 片段。该 profile 使用 SQLite、offline 模型模式和显式
`unsafe_development_tools` 宿主执行，只用于回归以下能力：

- 任务从提交到报告的基本闭环；
- 已标注规则的 synthetic precision/recall；
- Finding 是否引用当前 run 中的 Evidence；
- 账本是否非空且哈希链有效；
- provider request 和模型费用是否为 0。

它不验证 Docker、rootless 隔离、真实多文件数据流、Semgrep/Gitleaks/Syft/OSV、Replay 或真实项目质量。
即使实际执行了 40×3，也只能称为“40×3 synthetic smoke”，不能称为 v0.4 发布评测。

## Tool-backed benchmark（外部环境到位后运行）

```powershell
uv run python scripts/evaluate.py `
  --profile tool-backed `
  --cases evaluation/real-projects.json `
  --toolchain-evidence .local/toolchain-evidence.json `
  --sandbox-runner-url http://127.0.0.1:8010 `
  --repetitions 3 `
  --timeout-seconds 300 `
  --output evaluation-tool-backed.json
```

tool-backed profile fail closed，要求：

- 数据集条目使用 `project_path`，不得以内联 `source` 冒充真实项目；
- Linux/amd64 独立 rootless Runner；
- Bandit、Semgrep、Gitleaks、Syft、OSV 和 staging helper 均有非零 SHA-256 digest；
- Semgrep 规则包、离线 OSV 数据库和评测数据集均有 SHA-256；
- toolchain evidence 中的数据集 digest 同时绑定 case manifest 与所有被引用项目文件。

`toolchain-evidence.json` 是 operator 提供的部署证据清单，不是远程证明或密码学签名。其最小结构为：

```json
{
  "platform": "linux/amd64",
  "runner_isolation": "dedicated-rootless",
  "images": {
    "bandit_python_audit": "sha256:<64-hex>",
    "semgrep_sast": "sha256:<64-hex>",
    "gitleaks_secret_scan": "sha256:<64-hex>",
    "syft_sbom": "sha256:<64-hex>",
    "osv_dependency_audit": "sha256:<64-hex>"
  },
  "staging_image_digest": "sha256:<64-hex>",
  "semgrep_rule_bundle_digest": "sha256:<64-hex>",
  "osv_database_digest": "sha256:<64-hex>",
  "dataset_digest": "sha256:<64-hex>"
}
```

当前仓库没有提交 `evaluation/real-projects.json` 和对应真实多文件项目，因此 tool-backed 命令目前应失败，
而不是生成虚假的通过报告。

## 报告指标语义

- `precision`、`recall`：按每个 run 的规则 ID 集合计算 micro average。
- `high_critical_recall`：没有 HIGH/CRITICAL 标注时为 `null`，不按 100% 处理。
- `finding_to_evidence_completeness`：没有 Finding 时为 `null`。
- `ledger_verification_rate`：只统计存在账本事件的 run；空账本不是有效账本。
- `replay_verification_rate`：未执行 Replay 验证时为 `null`。
- `coverage.exact_40x3_executed`：必须观察到 40 个唯一 case、每个恰好 3 次且无重复 key 才为 true。
- `release_gate_eligible`：只有 tool-backed profile 满足完整工具、语言、Replay 与指标门槛时才可能为 true。

## 下一轮发布候选门

对需要严格候选 pin、至少 5 个 randomized blocks、固定 ITT 分母、域级非退化及
tool/EIRS accepted-delta 净增益的评测，使用
[`scripts/evaluate_release_candidate.py`](../scripts/evaluate_release_candidate.py)；
完整的 Luna pin、失败留痕与离线执行流程见
[`docs/release-evaluation-v1.md`](../docs/release-evaluation-v1.md)。该门禁不会调用
live API，且任何已记录失败都会得到 `FAIL`。
# v0.8.2 contract path

The v0.8.2 evaluation boundary is implemented in `src/secmind_dev/` and is
invoked locally with:

```powershell
python -m tools.evaluation plan --arm v0.8.1-A --arm v0.8.2-default `
  --task task-01 --blocks 5 --scheme abba
```

The `seal` command stores the AgentReport, evidence set, input manifest,
typed attempts, failure capsules and quarantine records in filesystem CAS plus
SQLite. `verify` recomputes every referenced digest. `score` emits one
22-question security-capability row; `aggregate` keeps that `outcome_score`
separate from the optional 60-question `engineering_score`.

All arm comparisons must carry complete provenance and at least five
randomized blocks. If a control is missing, the comparison is reported as
`UNKNOWN_NOT_CONTROLLED` rather than being upgraded to a controlled A/B claim.
