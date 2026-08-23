# SecMind 公共接口契约 v1.7（v0.8）

公共 Pydantic 类型位于 `secmind.schemas`，运行时新生成对象携带
`schema_version="1.7"`。REST 路径继续使用 `/api/v1`；Schema 版本与 URL 主版本是两个
独立维度。

仓库中的 [`contracts/public-v1.6.json`](../contracts/public-v1.6.json) 和
[`contracts/golden-v1.6.json`](../contracts/golden-v1.6.json) 作为 v0.7 兼容快照保留；
v0.8 的冻结快照为 [`contracts/public-v1.7.json`](../contracts/public-v1.7.json) 和
[`contracts/golden-v1.7.json`](../contracts/golden-v1.7.json)。

## v1.7 Primary 与单一准入对象

- `RawPrimaryReceipt` 密封唯一权威 Primary 请求、响应、PromptArtifact、Schema、
  Context 与用量身份。
- `BaselineAdmission` 分离 provenance、semantic 和 admission 状态；来源绑定不再被误标为
  独立语义验证。
- `PublishedBaselineProjection` 保存下游节点不可覆盖的 Primary Finding/Evidence 集合。
- `EvidenceGapTicket` 将每次可选调查绑定到 snapshot、Primary digest、patch class、工具、
  预算和 release policy。
- `SealedAdmissionSnapshot` 是终态 Reporter 的唯一输入；Reporter 不得新增、删除或重新解释
  Finding。

`GET /api/v1/runs/{run_id}/evidence-gaps` 返回有界 ticket；
`GET /api/v1/runs/{run_id}/admission` 返回密封准入快照，快照尚未形成时返回 `409`。

## v1.6 Direct-first 审计对象（兼容）

内核不可变对象位于 `secmind.audit_kernel.contracts`，采用 `extra="forbid"`、冻结值语义
和内容 digest：

- `AuditUnit`：输入清单/profile/source digest、主文件、support paths/symbols、目标 CWE
  和 scope digest。`unit_id` 不含 run ID，因此相同不可变输入跨运行稳定；持久化键仍须
  包含 `(run_id, lane, unit_id)`。
- `PrimaryVerdict`：显式 `vulnerable | not_vulnerable | inconclusive`、CWE、source/sink、
  置信度、原因、局限、模型 receipt 和 Evidence 引用。
- `CandidateFlow`：工具发现的 source/sink、传播边、sanitizer、分支条件、工具/规则版本、
  flow verdict、置信度和 Evidence；`flow_id` 由规范化内容计算。
- `SemanticCertificate`：对 CandidateFlow 的确定性检查、Evidence 和证书 digest。
- `CriticVerdict`：只在合格冲突或证据缺口上产生的独立复核结论与 lineage/receipt。
- `GainPolicy`：获批工具、规则 bundle、CWE 范围、最低工具/Critic 置信度和策略 digest。
- `UnitDecision`：baseline/final verdict 与 CWE、动作、receipt、获批 flow、Critic、语义
  证书、策略、Evidence、原因和稳定 `decision_digest`。

`AuditUnitResult` 是不包含源代码的公共逐单元投影，至少包含：

```text
schema_version, unit_id, path, source_sha256,
baseline_verdict, final_verdict, action,
cwe, sink_line, confidence, primary_receipt_id,
decision_digest, evidence_ids, reason_codes, lane
```

`AgentReport.audit_units` 保存这些对象，并通过 `lane=final|shadow` 区分最终结果和影子候选。
正、负和不确定结论都必须作为独立记录输出；调用方不得从 Finding 缺席推断
`not_vulnerable`。

## GainGate 不变量

1. Primary review 先完成并持久化；工具、Critic 和治理层不得改写 baseline receipt。
2. v1.6 支持 `not_vulnerable -> vulnerable` 补漏和 `vulnerable -> not_vulnerable` 纠错；后者使用更高阈值，二者都不会降级为 inconclusive。
3. 接受修改必须同时满足：有效且启用的固定 `GainPolicy`、获批工具和规则 digest、方向匹配的
   candidate flow、相同 unit/CWE、连续合法 source-to-sink 证据、有效结构一致性证书、
   不同模型血缘且达到阈值的 Critic、完整 Evidence 引用和 authoritative PatchRelease。
4. 策略缺失/digest 错误、工具不适用或失败、结构检查失败、Critic 缺失/异常、证据不足、
   lineage 不独立时，返回 `KEEP_BASELINE`。
5. 接受修改后的 Evidence 是 baseline、flow、certificate 和 Critic Evidence 的并集；
   不允许通过增强删除基线证据。
6. 相同规范化输入产生相同 decision digest；同一持久化逻辑键出现不同不可变内容必须
   报冲突，不能以“最后写入者胜出”覆盖。

这些是结构性非回退约束，只说明辅助组件故障时保留已取得的 Direct 基线，**不证明**
模型认知质量或 F1 相对 Direct 已提升。效果发布仍受配对 A/B 门控制。

## Shard、持久化与截止时间

- Primary review 以 1–6 个 `AuditUnit` 的稳定 shard 执行；receipt 保存输入、profile、
  Prompt、响应、完成单元、attempt、状态和 digest。
- Shard 状态为 `succeeded | partial | failed`。单个非法 item 只影响该 item；已提交
  `PrimaryVerdict`/`UnitDecision` 不因后续 shard 失败回滚。
- baseline、final 和 shadow 是独立 lane。持久化对象由 run authority/fence 校验，恢复时
  相同逻辑键只能读回同一内容。
- 每个 run 使用一个从 `started_at + max_runtime_seconds` 派生的绝对 `deadline_at`。
  重试、恢复和新 shard 共享该截止时间，不能各自重新获得完整时长。
- deadline 或模型调用预算不足时不再创建新调用；系统使用已持久化单元生成 partial
  结果。只有持久化冲突、数据库损坏或无法对账等情况才应升级为恢复异常。

外部 provider 请求不是 exactly-once；可承诺的是逐单元逻辑结果幂等，以及 provider
用量与持久化 receipt/decision 均可对账。重复请求和费用必须可见，恢复不得据此虚构
第二个逻辑结论。

## 核心对象

- `TaskRequest`：目标、附件、授权范围、限制、预期产物和创建幂等键。
- `PlanStep` / `StepRuntime`：依赖、能力、失败策略、输出契约、预算与运行状态。
- `WorkItem` / `StepPatch`：父图向受控 Worker 下发的最小输入与确定性返回补丁。
- `ToolManifest` / `ToolContext` / `ToolResult`：工具声明、执行授权和结构化结果。
- `AgentState` / `RunSummary`：运行真源投影、队列、lease、预算和当前步骤。
- `Evidence` / `Finding` / `ArtifactRef`：结论、内容哈希、来源定位和不可变产物。
- `ApprovalRequest` / `ApprovalResponse`：与 run、step、参数哈希和 fence 绑定的一次性审批。

## B 组 API

| 方法 | 路径 | 用途 |
|---|---|---|
| POST | `/api/v1/uploads` | 安全上传并返回不可变引用 |
| POST | `/api/v1/tasks` | 幂等创建任务 |
| GET | `/api/v1/runs` | 分页与状态过滤 |
| GET | `/api/v1/runs/{run_id}` | 状态、计划、预算与 lease 摘要 |
| GET | `/api/v1/runs/{run_id}/report` | JSON、Markdown 或 SARIF 报告 |
| GET | `/api/v1/runs/{run_id}/evidence-gaps` | 证据缺口编译摘要与有界调查 ticket |
| GET | `/api/v1/runs/{run_id}/admission` | 终态密封准入快照 |
| GET | `/api/v1/runs/{run_id}/ledger` | 账本分页、gap 回补与链验证 |
| POST | `/api/v1/runs/{run_id}/approvals/{request_id}` | 批准、拒绝或编辑参数 |
| POST | `/api/v1/runs/{run_id}/cancel` | 持久取消 |
| POST | `/api/v1/runs/{run_id}/recover` | 人工恢复 `RECOVERY_REQUIRED` |
| GET | `/api/v1/tools` | 工具 Manifest 与健康状态 |
| GET | `/api/v1/skills/external` | 分页读取固定来源的 L5 外部 Skill 元数据卡 |
| GET | `/api/v1/runs/{run_id}/skills` | 查看逐步骤 Skill 绑定、上下文物化和工具调用状态 |
| GET | `/api/v1/runs/{run_id}/artifacts/{artifact_id}` | 授权下载并复验产物 |
| WS | `/api/v1/runs/{run_id}/events` | 按 sequence 回放和实时事件 |

其余调查、证据、时间线和治理视图以服务生成的 OpenAPI 为准。

## 提示词运行时契约

`PromptContext` 仅包含可信语言、框架、CWE、证据缺口、覆盖率、预算和内容 digest，不包含原始
源码、工具 stdout、Secret 或 Gold。`PromptSelector` 按版本化策略确定性选择；`PromptArtifact`
在模型请求前持久化，并绑定安全内核、角色、输出 Schema、模板、Context、Selection 和 Plan
digest。Provider 重试与恢复复用同一 Artifact。

目录包含 69 条正文完整的 reviewed 策略，分别服务 Planner、Primary、Critic 和 Repair。API 可
预览其确定性路由，但 `catalog/adaptive` 仍只接受 `APPROVED` 版本；未完成私有 matched A/B 和
人工签名时，系统回退到已冻结的 fixed Direct 提示词。质量与晋级规则见
[`v0.7-prompt-intelligence.md`](v0.7-prompt-intelligence.md)。

调查生命周期库另提供 195 条 reviewed 策略，对 `intent_analyst`、`plan_author`、
`security_plan_critic`、`independent_plan_reviewer`、`evidence_verifier`、`reproducer` 和
`reporter`，以及 `repository_scout`、`sast_specialist`、`secret_specialist`、
`dependency_specialist`、`correlator_analyst` 和 `memory_curator` 各配置 15 条。
`GET /api/v1/prompts/lifecycle` 只返回身份、路由标签和 digest；
`POST /api/v1/prompts/lifecycle/preview` 只做确定性选择，不执行模型，不暴露正文。确定性控制节点
不会为了“消费提示词”而改成模型调用；这些策略仅为现有或后续启用的模型化角色提供受审查输入。

## C 组工具边界

C 组工具只能依赖 `ToolManifest`、`ToolContext` 和 `ToolResult`，不得导入完整
`AgentState`、直接写数据库或直接调用 Docker。唯一正式执行入口为
`ToolBroker.execute()`；平台依次完成输入校验、策略与风险计算、审批消费、预算与幂等
Invocation、capability ticket、Runner 执行、输出/产物校验和 Outbox 记录。

工具信号只能形成 `CandidateFlow`/Evidence。工具不能直接提交最终标签，也不能把
`NOT_APPLICABLE` 或零发现冒充“已证明安全”。

签名 Skill 必须在 `PlanProposal` 封存前绑定到 `PlanStep.skill_ids`，再进入 ContextPack、
WorkItem 和 AgentWorkContract。外部 Skill 卡固定为 L5 不可信数据，不得出现在
`AgentWorkContract.skill_bindings`，也不得授予 Tool、网络、Scope 或审批权限。持久 Worker
收到空 Skill 绑定时必须以 `SKILL_BINDING_REQUIRED` 失败关闭。

## 模型模式与成本契约

- `offline` 是默认模式：禁止真实 provider 网络调用，真实费用为 0。
- `mock` 仅允许使用注入的测试客户端；没有注入客户端时策略校验失败。
- `live` 必须显式开启 `allow_live_models`，同时要求非 demo、有效凭据、HTTPS 和可信
  Base URL allowlist。
- 模型目录是闭集，未知 ID 被拒绝。`max_model_tier` 的配置上限和不可覆盖硬上限都是
  `5.4`；`gpt-5.6` 及更高档位不能通过策略校验。
- fallback 档位不得高于 planner 或 worker。每次 provider 请求（含 retry、repair 和
  fallback）都必须纳入请求数、Token、费用和延迟记录。

## 版本规则

所有 REST、WebSocket、报告、账本和工具对象必须携带 `schema_version`。v1.x 只允许
向后兼容地增加可选字段；删除、改名或改变既有语义必须升级主版本。修改公共类型时必须
同步更新 Pydantic Schema、OpenAPI、机器快照、契约测试和跨组说明。

v0.8 已实现 Primary 语义保真、typed evidence gap 和单一密封准入。只有候选版本在
相同输入、模型、Prompt、预算和截止时间下证明 Coverage 不下降、目标 CWE 错误不增加
且配对 F1 改善后，才能从候选路径晋升为已验证发布。当前文档不作 F1 提升声明。
