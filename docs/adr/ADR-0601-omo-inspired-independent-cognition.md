# ADR-0601：借鉴 OMO 认知职责，但保持独立可信运行时

- 状态：Accepted for v0.6 design
- 日期：2026-07-15
- 决策范围：WP30 来源治理、后续 Planning/Team/Collaboration 实现边界

## 背景

SecMind v0.5 已有较强的可信控制面，但意图分析、计划审查、专业分工、独立反证和
Evidence Gap 补证仍较薄弱。一个本地 OMO / oh-my-openagent 快照展示了角色分离、
有界委派、上下文续接和 QA 完成审计等有价值的行为规格。

该快照同时存在不适合作为 SecMind 运行时或源码来源的边界：TypeScript/Bun 技术栈、
文件/进程内状态、自由文本协作、较宽工具权限、上游结构变化、根项目 `SUL-1.0`
许可证，以及本地快照缺失可验证 Git tag/commit。

## 决策

SecMind 只吸收通用设计理念和行为规格，并用 Python、Pydantic、LangGraph 和
PostgreSQL 独立实现。OMO 不进入运行时、构建链、依赖树或发行物。

采用的职责模式：

1. Intent Analyst 识别歧义、缺口和不可变 scope；
2. Plan Author 产生不可执行的结构化提案；
3. Security Critic 主动检查风险、证据、预算和 fallback 缺口；
4. 确定性 Validator 才能授权 PlanContract；
5. Specialist 接受 `TASK / GOAL / STOP WHEN / EVIDENCE` 工作合同；
6. Verifier 将证据缺口物化为有界 EvidenceRequest；
7. Completion Gate 逐项核对 RequirementObligation 和 durable receipt。

所有认知输出都是不可信提案，不能直接修改 scope、policy、budget、model、approval、
ToolManifest 或运行状态。工具执行仍只能经过 Coordinator、PDP 和 Atomic Tool Broker。

## 来源与许可边界

- 本仓库及正式发行物未复制、移植或改编 OMO 源代码，`copied_files` 必须持续为空；
- 本地快照没有可验证的 Git provenance，`upstream_tag`、`upstream_commit_sha` 和
  `archive_sha256` 保持未知，而不是猜测填写；
- 设计人员已阅读本地源码，因此不宣称严格 clean-room；
- 比赛和公开仓库的 OMO SUL `copied_files` 必须为空；
- 不复制 OMO Prompt、Skill、team/delegate core、rules-engine 或后台执行代码；
- 若未来需要任何源码复用，必须另立 ADR，并先取得可验证上游来源、适用许可、必要授权和
  学校/赛事原创性审查。

权威机器可读记录为 [docs/provenance/omo.yaml](../provenance/omo.yaml)。

## 后果

正面后果：

- 获得更清楚、可评测的认知职责，而不形成第二套运行时真源；
- 保留 lease/fence/CAS、Broker、Evidence 和预算的安全边界；
- 避免 Node/Bun 供应链、部署和许可证复杂度；
- 能用 Schema、事务和故障测试证明协作语义。

代价与限制：

- 必须自行实现并维护 Planning Council、WorkContract、typed collaboration 和 replan；
- 不能把 OMO 演示行为当作 SecMind 已完成能力；
- 正式版仍需独立 rootless Runner、真实固定工具和 ground-truth 评测证明质量收益；
- 多 Agent 若不能在消融实验中提升质量，应缩减，而不是为展示而保留。

## 验证要求

- provenance manifest 的 `copied_files` 始终为空；
- Python/容器/Node 依赖清单中不存在 OMO、Bun 或 OpenCode runtime；
- 上传仓库的 AGENTS/rules/Prompt 只能作为不可信数据；
- 普通 CI 为 offline/mock，真实模型请求和费用为 0，模型等级不高于 5.4；
- 后续每个认知 WP 提交 Pydantic Schema、事务/恢复测试、安全测试和 QA Evidence Pack。
