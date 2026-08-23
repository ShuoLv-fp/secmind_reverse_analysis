# DeepSeek V4 Flash 配对评测说明

本次评测比较正式 v0.8 基线 `2f907197` 与队友融合候选 `49bbefa`。两臂使用同一 12 题固定 cohort、同一评测器、同一 Prompt/预算、DeepSeek V4 Flash、并发 2、每题 420 秒上限，各运行 1 轮。密钥只从进程环境注入，未写入仓库或评测摘要。

## 结果

| 指标 | v0.8 基线 | 融合候选 | 变化 |
|---|---:|---:|---:|
| Overall | 0.808333 | 0.916667 | +0.108334 |
| Exact-CWE F1 | 0.666667 | 0.782609 | +0.115942 |
| Exact-CWE TP / FP / FN | 7 / 5 / 2 | 9 / 5 / 0 | +2 / 0 / -2 |
| Finding→Evidence 完整率 | 12/12 | 14/14 | 均为 100% |
| 账本验证率 | 12/12 | 12/12 | 均为 100% |
| Provider attempts | 14（0 失败） | 13（1 失败） | -1 attempt，+1 失败 |
| 总 Token | 134,991 | 112,044 | -22,947（约 -17.0%） |
| 严格 SUCCESS | 3/12 | 1/12 | -2 |
| 累计任务耗时 | 1,007,997 ms | 1,009,594 ms | 基本持平 |

融合候选在这一轮中多命中 2 个正确 CWE，未增加误报，并减少约 17% Token；这是有价值的质量/成本信号。与此同时，它有 1 次 Provider 失败，并因可信证据不足而更保守地输出 `PARTIAL`。比较器的严格终态门禁因此失败：

```text
non_regression_passed = false
failed_checks =
  operational_success_rate_non_regression
  baseline_operational_success_rate
  fusion_operational_success_rate
  fusion_live_provider_success_rate
```

这意味着融合候选不能宣称“发布门禁通过”。`PARTIAL` 结果仍经过密封 Admission、精确路径/SHA/Evidence 校验和哈希账本验证；它们不能被事后提升为 SUCCESS。高耦合候选能力继续默认关闭。

## 评测器缺陷修复

第一次配对暴露了评测 staging 随机目录名泄漏到 Finding/Evidence 路径的问题。修复位于输入装配边界：随机目录只承担隔离，传给产品的 attachment 保留公开 manifest 的顶层路径。密封投影仍使用精确路径匹配，没有加入 suffix fallback，也没有修改已封存结果。修复后重新执行了两臂完整 12 题，本文只引用重跑后的 Seal。

## 可复核身份

- 基线 commit/tree：`2f9071975f5aafa1900ad66c3f965246f4a88f79` / `e982d724cb32c53e8f3bcd815fb81d41a67c0244`
- 融合 commit/tree：`49bbefa1db469d9f8f74af1070312322fedcbea8` / `2982387515a6a9e395bd9cd3b90d1f133ad684e8`
- 基线 prediction/envelope：`b6e4b73b43c0db53845ede06e1a3b5ee84e9e91978bd598bf2f2a0cb14fd9c12` / `dade2c1426046bb7829e2067738201eaf393eb6dfb9ce8cafdf10a683ba8890d`
- 融合 prediction/envelope：`d8070e4437cd03f20a7b64532f7071ce7ddf8d9a0dc8cd7bec3acf8933e241d8` / `0e6df486079c0ab8715d83b44589f1133f3e50b086a0eb1223b8d20f75d78ac5`
- `scores.json` SHA-256：`0a52fc108b29a38b0684d5ac7eef5070c46a9147626c8b124bad294188d60df1`
- `non-regression.json` SHA-256：`1450a59cadb31173c0985926da9e7d65276a186ce7630814bf8b746a0b550a58`
- `task-scores.csv` SHA-256：`551c99db6e67fa15d77de4606a3b9c407a555955d57a5b3df15abf13c2e4768e`

原始密封记录保存在仓库外的配对评测目录中；仓库只保存不含模型正文、私有答案和凭据的摘要与承诺值。

## 限制

- 仅 1 轮，不足以证明随机稳定性或把增益归因到单个模块。
- cohort 每题只有一个源码文件，不能用于有区分度的 Source Triage Recall@K 消融。
- 本轮没有 Docker/PostgreSQL 环境，因此不能替代容器、Semgrep 精度、rootless Runner 或 PostgreSQL 恢复验收。
