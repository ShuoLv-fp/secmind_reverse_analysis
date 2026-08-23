# 发布候选评测基础设施（P0-10 / P1-12）

`secmind_dev.release_evaluation` 与
`scripts/evaluate_release_candidate.py` 是脱离产品运行时的离线发布边界。
它们不导入 `orchestrator`、`llm` 或现有 prompting 持久化实现，也不会调用模型
供应商 API。

## 固定不变量

- 候选清单是可重建的 canonical JSON。它绑定 agent `git SHA`、commit tree、
  dirty/status 与工作树内容 digest；wheel、sdist、Bridge、adapter 的路径、版本、
  大小和 SHA-256；profile/effective env（secret-like key/value 被省略）；model
  parameters、prompt lineage、scorer、task-set、依赖文件和 lockfile digest。
- 运行记录使用 append-only JSONL hash chain。`SUCCESS`、`PARTIAL`、`TIMEOUT`、
  `CRASH`、`FAILED` 和缺失 cell 都被保留；缺失不被当作删失数据。
- paired ITT 分母固定为 `随机 block 数 × task-set 大小`，每个 arm 使用同一分母。
  失败和缺失观察的 ITT score/correct 均为 0；success-conditional 只作为附加视图。
- 计划至少五个 randomized blocks。Bootstrap 以 block 为 cluster，并同时报告
  paired sign test 及 Wilson 95% proportion CI。
- 所有 domain 必须 `candidate ITT >= baseline ITT`。tool 和 EIRS 的
  `accepted_delta_count` 分别计算 candidate − baseline 的净增益。
- 任一运行失败、ITT grid 缺失/重复、dirty 或 pin 不完整、domain 回退、bootstrap
  下界不为正、tool/EIRS 净增益不为正，都会使 gate 为 `FAIL`。报告仍会落盘，CLI
  以退出码 `2` 结束。

策略基线见 [`evaluation/release-gate-policy.json`](../evaluation/release-gate-policy.json)。

## 离线构建清单与计划

先在本地构建 wheel 和 sdist，再仅对本地产物取 hash：

```powershell
uv build
python scripts/evaluate_release_candidate.py manifest `
  --root . `
  --candidate-id secmind-luna `
  --candidate-version 0.8.6 `
  --wheel dist/secmind-0.8.6-py3-none-any.whl `
  --sdist dist/secmind-0.8.6.tar.gz `
  --bridge scripts/secmind_test3_v083_bridge.py `
  --bridge-version test3-bridge-pinned `
  --adapter scripts/secmind_test3_v083_bridge.py `
  --adapter-version test3-adapter-pinned `
  --profile tool-backed `
  --profile-config evaluation/profile.json `
  --environment evaluation/effective-env.json `
  --model-parameters evaluation/model-parameters.json `
  --prompt-lineage evaluation/prompt-lineage.json `
  --scorer evaluation/scorer.json `
  --task-set evaluation/task-set.json `
  --dependency-file uv.lock `
  --lockfile uv.lock `
  --output evaluation/release/luna-manifest.json

python scripts/evaluate_release_candidate.py plan `
  --arm direct --arm agent `
  --task T1 --task T2 --task T3 `
  --blocks 5 --seed 20260817 --scheme abba `
  --output evaluation/release/luna-plan.json
```

`task-set.json` 可以是 `{ "tasks": [{"task_id": "T1", "domain": "logs"}] }`
或字符串数组。其原始文件 digest 会进入 manifest；不要在评测后编辑 task-set、
scorer、Bridge、adapter 或产物。

`evaluation/release/` 和 `evaluation/runs/` 是预留的生成输出目录，不会反过来污染
agent 工作树 digest；源代码、未忽略的其他 dirty/untracked 文件仍会被记录并触发
clean-tree gate。

## Luna 执行 pin 流程

Luna 运行前应在一个干净、已 pin 的 checkout 完成以下流程：

1. 记录 `git rev-parse HEAD`、`git rev-parse HEAD^{tree}` 和
   `git status --porcelain=v1 --untracked-files=all`；发布 checkout 必须 clean。
2. 使用锁定的 Python/uv 环境执行 `uv sync --locked`，并构建 wheel/sdist；将两个
   文件和 Bridge/adapter 复制到只读 artifact 目录。
3. 记录 Bridge、adapter、profile、非 secret effective env、model parameters 和
   prompt lineage。每一个值必须在任务开始前冻结，不能按最高分挑选。
4. 先写入上述 manifest 和 randomized plan，再启动任务。每完成一个任务（包括
   timeout/crash）立即追加一条 JSONL run record，`run_id` 不得复用。
5. 运行纯离线 report 命令。完成后保存 `manifest.json`、`plan.json`、原始
   `runs.jsonl`、`report.json` 及依赖/产物清单；只把 gate 结果和这些文件交给发布审查。

示例（Luna 已经生成本地 runs 后）：

```powershell
python scripts/evaluate_release_candidate.py report `
  --manifest evaluation/release/luna-manifest.json `
  --runs evaluation/release/luna-runs.jsonl `
  --task-set evaluation/task-set.json `
  --plan evaluation/release/luna-plan.json `
  --baseline-arm direct --candidate-arm agent `
  --bootstrap-draws 5000 --seed 20260817 `
  --output evaluation/release/luna-report.json
```

检查 `luna-report.json` 的 `gate.status` 必须为 `PASS`。任何 `FAIL` 都应保留原始
失败记录并停止发布；不要删除失败行后重跑 aggregate，也不要把 success-conditional
分数当作 ITT 分数。当前开发机禁止调用 live API；若 Luna 的真实实验需要网络，网络
执行与本离线 gate 分离，且必须在 run record 中明确记录 provider/live 状态后重新审查
策略。

## 本地验证

```powershell
pytest -q tests/test_release_evaluation_infra.py
ruff check src/secmind_dev/release_evaluation.py scripts/evaluate_release_candidate.py
mypy src/secmind_dev/release_evaluation.py --no-incremental
```

这组检查只验证 manifest、ledger、统计和门禁逻辑，不替代 Linux rootless Runner、
外部工具 digest 或 Luna 的真实模型运行。
