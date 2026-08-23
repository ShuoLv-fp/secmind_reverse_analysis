# clean v0.7.1 DeepSeek 诊断实验

本目录保存 SecMind v0.8 设计阶段对 clean v0.7.1（`86bea9f`）的诊断性实测。产品模型为 `deepseek-v4-flash`；Codex CLI 审计结果不进入跑分。

## 范围

- `smoke`：1 题，Direct 与 v0.7.1 各 1 次。
- `stratified7`：七个领域各 1 题，1 次重复。
- `stratified21`：七个领域各 3 题，1 次重复。
- `codeaudit15`：代码审计 15 题，1 次重复。
- `evtx3x3`：三个 EVTX 题，各 3 次 v0.7.1 重复；不重复运行 Direct。

初始四个切片的 44 个槽位只有 33 个 unique task，不能把它们当作 44 个独立样本。EVTX 3×3 继续重复其中三题。

## 最强结论

- EVTX 3×3 的同回执 Primary 平均分为 `0.711111`，最终为 `0.200000`；8/9 退化、0 次提升，9/9 最终 Finding 为空。
- codeaudit15 中同回执 Primary 与最终均为 `0.873333`；25 次工具调用没有形成可评分增益。
- Direct 与 v0.7.1 使用独立随机模型采样，任何两臂分差均为描述性结果，不是 Agent 因果效应。
- 当前综合 scorer 在正例中只选择最高分 Finding，不能充分惩罚额外误报或多漏洞漏报；本目录不是发布级质量声明。

## 复算

离线复算不会调用 Provider：

```powershell
python scripts/analyze_v081_pilot.py `
  --pilot-root evaluation/v081-deepseek-clean-v071-pilot-20260730 `
  --public-root <综合测试集/公开题目> `
  --private-root <综合测试集/私有评分> `
  --output-dir evaluation/v081-deepseek-clean-v071-pilot-20260730/analysis
```

复算输出：

- `analysis/summary.json`
- `analysis/task-scores.csv`
- `analysis/reproducibility.json`

## 完整性边界

- 所有 seal 的 prediction commitment、round submission hash 和私有答案文件哈希已重新验证。
- 每次离线复算都会把当前 evaluator、scorer 和 analyzer 的 SHA-256 同步写入
  `summary.json` 与 `reproducibility.json`，避免分析脚本升级后记录静默漂移。
- seal 中的 `code_manifest_sha256` 实际是 Git tree OID（40 hex），字段名不准确；真实值记录为 `source_tree_oid`。
- 历史 seal 的 `arm` 值仍写作 `v07`，但实际产品源由 commit `86bea9f` 和 tree OID
  绑定为 v0.7.1；新的 evaluator 已将臂名称收敛为 `v071` / `v071_primary_only`，禁止再用
  一个无语义差异的标签冒充不同产品版本。
- 生成这些 pilot 的 evaluator 当时是被 `.gitignore` 排除的本地脚本，旧版 evaluator SHA-256 没有进入 seal，因此本实验只能是诊断证据。当前已将 evaluator/scorer 纳入 v0.8 分支并增加自哈希、seal 验证和“先验 seal、后开 Gold”逻辑。
- `run.stdout.log` / `run.stderr.log` 是本地运行日志，不属于正式预测 commitment。
