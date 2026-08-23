# SecMind 维护者指南

这份文档回答两个问题：一次请求如何穿过系统，以及修改某项能力时应该从哪里开始。
版本设计文档解释“系统要做什么”，本文只解释“代码现在在哪里、边界为什么这样划分”。

## 先读这五个入口

| 目标 | 入口 | 不应直接修改 |
|---|---|---|
| 调整 HTTP 生命周期、认证或 OpenAPI | `src/secmind/api.py` | Agent、数据库事务 |
| 增删 run API | `src/secmind/api_runs.py` | `AgentState` 内部推进规则 |
| 调整图节点或路由 | `src/secmind/orchestrator.py::_build_graph` | Tool 的 subprocess/Docker 实现 |
| 增加或修改工具 | `src/secmind/tools.py::ToolBroker` 与 Manifest | API 或 Agent 中直接执行工具 |
| 修改证据完成条件 | `src/secmind/orchestration/evidence_projection.py` 与 CompletionGate | LLM 提示词中隐式实现规则 |

阅读一个模块时先看文件 docstring，再看公开类 docstring。私有兼容方法如果只有几行，真实实现位于它调用的协作者中。

## 一次代码审计请求的路径

```text
api.py
  -> api_runs.py:create_task
  -> RunService.submit
  -> PostgreSQL run queue
  -> RunWorker（lease + fence）
  -> SecMindOrchestrator.start/resume/recover
  -> LangGraph 节点
  -> DagScheduler / BoundedWorker
  -> ToolBroker.execute
  -> sandbox-runner
  -> DeterministicReducer / Verifier / CompletionGate
  -> Reporter + ledger/outbox
```

API 只转换协议，Service 只表达用例，Orchestrator 只路由，Broker 是唯一工具执行入口，数据库是运行时真源。
如果一处改动绕过了这条依赖方向，即使代码更短也属于错误重构。

## Orchestrator 内部地图

`SecMindOrchestrator` 仍是迁移中的兼容 façade，方法按运行顺序排列并用分区注释导航：

1. 图拓扑和 `start/resume/recover` 公共生命周期。
2. ingest、Parser、TaskSpec 和场景路由。
3. Repository context、策略、计划和合同。
4. DAG 调度、隔离 Worker 和确定性 Reducer。
5. 证据补充、Direct-first 审计和相关性分析。
6. 完成门禁、审批、报告和记忆提交。

已迁出的协作者：

- `orchestration/evidence_projection.py`：无副作用的证据义务、输入哈希、context 投影。
- `orchestration/scenario_execution.py`：无模型、无工具、无路由权的离线场景执行。

不要再向 `orchestrator.py` 添加新的场景大分支。新逻辑应接收明确依赖和 `AgentState`/专用契约，不能接收整个 Orchestrator。

## 常见修改方法

### 增加一个 API

1. 选择现有 `api_*` 领域模块；没有合适模块时才新增文件。
2. Handler 只做请求校验、调用 Service、映射 404/409 和序列化。
3. 业务规则进入 Service 或领域协作者，不能写在 FastAPI 闭包内。
4. 保持 `schema_version`、认证和 OpenAPI snapshot 一致。

### 增加一个工具

1. 声明 `ToolManifest`、JSON Schema、risk、权限、digest 和资源上限。
2. 通过 Registry 注册，让 Planner 按 capability 发现。
3. 只实现 Broker/Runner 协议；Agent 不得获得命令、镜像或 Docker socket。
4. Finding 必须引用持久 Artifact/Evidence，不能引用临时容器路径。

### 修改完成条件

1. 先写清 RequirementObligation 或 OutcomeContract 的不可变规则。
2. 在纯投影中形成可测试的输入/输出，不在 Prompt 中隐藏确定性规则。
3. CompletionGate 和调查完成门必须都通过；不能只检查“有 evidence_id”。
4. 兼容重放时使用稳定 ID、排序和 digest，避免并行返回顺序改变结果。

### 修改持久化

1. 生产只允许 Alembic；不要依赖 `create_all()` 补表。
2. run 的推进写入必须带有效 fence，状态更新使用 CAS。
3. 状态和 outbox 在同一事务提交；发布事件发生在提交之后。
4. 幂等键相同但 payload 不同是冲突，不是成功重放。

## 注释和命名约定

注释解释无法从类型直接看出的原因：事务边界、fence、重放、风险不可降级、证据为何不足。不要给赋值、循环和明显条件写逐行翻译。

- 模块 docstring：说明职责、允许的副作用和禁止越过的边界。
- 类 docstring：说明它在系统中的角色，而不是重复类名。
- 函数 docstring：公开 API、安全边界和非直观返回语义必须写；简单私有 getter 可省略。
- 名称优先使用领域词：`claim_tool_invocation` 比 `process_record` 清楚，`verified_evidence_ids` 比 `items` 清楚。
- 普通函数建议不超过 60 行；事务/状态机函数超过 100 行时应提取有名称的阶段。

## 当前技术债务和迁移顺序

仍需逐批瘦身的文件是 `orchestrator.py`、`investigation/store.py`、`tools.py`、`service.py`、
`unit_of_work.py` 和 `schemas.py`。迁移顺序及兼容策略见
[代码整理与可维护性重构方案](codebase-refactoring-plan.md)。不要为了文件行数一次性重写这些模块；每次只迁移一个完整职责，并以相关契约和离线回归证明行为未变。

## 本地验证

```powershell
$env:SECMIND_MODEL_MODE = "offline"
$env:SECMIND_ALLOW_LIVE_MODELS = "false"
uv run ruff format --check .
uv run ruff check .
uv run mypy src
uv run pytest -q
```

这些命令不会调用真实模型。开发和测试模型上限仍由配置与代码双重锁定在 5.4。
