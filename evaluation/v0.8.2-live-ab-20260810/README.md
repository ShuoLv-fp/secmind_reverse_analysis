# SecMind v0.8.2 DeepSeek V4 Flash 实测报告

## 技术摘要

在 Bridge 1.2.0、DeepSeek V4 Flash、6 workers、seed 8202、相同 22 个代码审计任务和两轮运行条件下，v0.8.2 的 capability 均分为 **80.6487**，v0.8.1 满血版为 **55.6439**，绝对提升 **25.0047 分**，相对提升 **44.94%**。两轮分别提升 32.8693 和 17.1402 分，候选版没有出现一次 `3 requests + 0 tokens` 故障；基线出现 17 次。

这说明 v0.8.2 集成版本在本次端到端测试中显著优于 v0.8.1。它不证明每一个修复都独立产生增益，也不构成“Agent 架构优于 Direct 模型”的因果证据：官方比较器明确标记 `NOT_A_DIRECT_BASELINE`，并禁止 architecture-only claim。

## 关键结果

| 指标 | v0.8.1 | v0.8.2 | 变化 |
|---|---:|---:|---:|
| 22题×2轮 capability 均分 | 55.6439 | 80.6487 | +25.0047 |
| 44 题次正确数 | 25 | 38 | +13 |
| 题次 task score 均分 | 51.2917 | 73.2950 | +22.0033 |
| Provider requests | 103 | 75 | -28 |
| Model tokens | 236,371 | 212,280 | -24,091 |
| Tool calls | 41 | 20 | -21 |
| 具备有效 path+hash 的题次 | 16 | 29 | +13 |
| `3 requests + 0 tokens` | 17 | 0 | -17 |
| 题次耗时求和（秒） | 4,704.66 | 2,484.68 | -2,219.98 |

官方全套件比较会把未选中的 38 题计为 0 分/平局，因此宏观增量被稀释为 +4.8407；代码审计域增量为 +16.1358。配对 bootstrap 95% 区间为 `[1.5432, 8.4494]`，McNemar exact p 为 `0.0390625`。这组统计支持“本次集成版本总体改善”，但两边都触发了预注册的第三轮稳定性规则。

## 改进来自哪里

实测最直接的变化是可靠性：基线的 17 个三请求零 Token 失败在候选版中清零，同时请求数、Token 和累计题次耗时下降。代码层还引入不可变 Direct Anchor、append-only CandidateStore、先关联后准入、真实独立 Delta Critic 路径、signed Skill/Knowledge 的受限路由影响，以及证据顶层 path/hash 投影。

这些机制不是自由群聊。Knowledge/Skill 只能为平台已批准的工具排序；Scout 只能产生候选；Critic 只对非 Java 冲突或修正 delta 发出有界授权；最终只有一个 typed-delta Admission Authority 可以改变增强报告，Anchor 始终保持字节不变。

本次 44 题次中没有形成需要 Critic 授权的非 Java 冲突，Critic 因 `no_non_java_conflict` 安全跳过；其真实 provider 调用和授权对 Admission 的影响由 `tests/test_v082_anchor_integration.py` 覆盖。因此不能把 live 总提升单独归因于 Critic。

## 范围、口径与方法

- Cohort：`extended-code-audit-22-v2` 固定的 22 个代码审计任务。
- Denominator：2 轮共 44 个题次；capability 使用 scorer 的 `outcome_score`，不是全 60 题 engineering suite score。
- Baseline：SecMind v0.8.1 满血融合版；Candidate：SecMind v0.8.2。
- 控制项：相同 Bridge 1.2.0、模型、workers、seed、数据集与评分器；比较器报告 0 个 control/harness/input mismatch。
- 运行隔离：每题独立进程，不共享会话。
- 凭据：仅在运行进程环境中注入，未写入配置、制品或本报告。

完整任务级对照见 `paired-tasks.csv`，聚合数据见 `results.json`。真实 E253 结果已由 CAS 密封为 `seal-644af730b28f8027c10da51814716332deaed2b9bd74d1d73870cc4f459e1ec2`，`verification.json` 证明 Finding/Evidence 1/1、路径与 SHA 均有效。

## 局限与稳健性

1. 只有两轮；候选和基线都触发了第三轮稳定性规则，因此不能把数值当成最终长期均值。
2. 比较基线不是 Direct 模型，不能回答“Agent 是否优于 Direct”；该问题需要相同 payload、模型参数、预算和超时的独立 Direct arm。
3. Provider 未返回可验证的费用，官方 cost/time gate 保持 `UNKNOWN`。Token 与题次耗时改善只能作为代理指标。
4. 这是整包版本 A/B，不是 29 个修复的逐项消融；不能从总分推导每个节点的独立贡献。
5. 第二轮仍有两个 100→0 的明显波动任务，说明模型随机性/尾部失败尚未完全消失。
6. A/B 使用的 Agent SHA 为 `8ca9245`。A/B 后仅修复了真实 Seal 暴露的多行 Evidence 和哈希回填合同 Bug，没有改变审计推理路径；最终发布 SHA 会不同。

## 建议的下一步

1. 按预注册规则追加第三轮，并随机化 arm 顺序，确认均值增益与尾部波动。
2. 增加真正 Direct arm，封存完全相同的输入字节、模型参数、输出预算与超时，单独回答架构增益。
3. 对第二轮退化的 `T3S-6BA7944973`、`T3S-E76C62CA60` 做只读失败胶囊复盘，不临时按题调参。
4. 在下一轮统计 Critic 触发数、授权数、拒绝数和相对 Anchor 的净 delta，避免把“存在节点”误判为“节点有增益”。

## 图表设计记录

- 两轮 capability：分组柱状图；两轮是离散比较，不使用趋势线。
- 可靠性与证据：精确值表；指标量纲不同，不强行放进同一双轴图。
- 来源：`results.json`、`paired-tasks.csv`、`run-identity.json`、`seal.json` 与 `verification.json`。

## HTML 验证说明

`artifact.json` 已通过官方 Schema/数据/来源校验并由官方便携报告构建器生成自包含 HTML。Chromium 最终 QA 被共享阅读器的 Windows `100vw` 顶栏问题阻断：纵向滚动条将 `document.clientWidth` 降为 1425px，而顶栏仍为 1440px，形成 8px 横向溢出。DOM 取证见 `report-verification.json`。没有修改生成器或手工注入 CSS 来掩盖该问题；报告内容、图表和来源控件均正常渲染。
