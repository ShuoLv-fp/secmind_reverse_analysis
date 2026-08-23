# SecMind 代码整理与可维护性重构方案

## 结论

当前问题不是单纯“文件太多”，而是少数文件承担了过多职责。仓库约有 105 个生产 Python
文件、4.9 万行生产代码，但核心复杂度集中在少数巨型模块：

| 模块 | 规模（重构前） | 主要问题 |
|---|---:|---|
| `orchestrator.py` | 约 4,700 行 | 图装配、场景执行、调度、证据、完成门禁和报告集中在一个类 |
| `investigation/store.py` | 约 1,750 行 | ORM、对象仓库、收据、用量和 mailbox 共用一个实现 |
| `tools.py` | 约 1,640 行 | Broker 协议与具体工具适配器耦合 |
| `service.py` | 约 1,560 行 | API 用例、恢复、回放和 Worker 生命周期混合 |
| `unit_of_work.py` | 约 1,550 行 | 多领域表模型与事务命令集中 |
| `prompting/lifecycle_library.py` | 约 1,450 行 | 大量声明式提示内容留在 Python 源码中 |
| `schemas.py` | 约 1,400 行 | 100 个公共模型共用一个文件 |
| `api.py` | 1,105 行 | 应用装配和几十个端点定义混合 |

源代码中只有约 313 行独立注释，约 306 个 docstring，而函数和类合计超过 2,100 个。
应增加的是“边界、约束和原因”说明，不是逐行复述代码。

## 已完成的整理

当前已完成三个高收益、低行为风险的职责迁移：

- `api.py` 只保留应用生命周期、认证/OpenAPI 策略和路由装配。
- `api_system.py` 负责健康检查、就绪检查、指标和原子上传。
- `api_catalogs.py` 负责工具、Parser、场景、Skill、能力和有效策略的只读投影。
- `api_runs.py` 负责任务提交、run 查询、报告/回放、账本和操作命令的 HTTP 适配。
- 保留已有 URL、响应模型、OpenAPI 和旧私有辅助函数兼容入口。
- `api.py` 从 1,105 行降至约 149 行，`create_app()` 已成为可完整阅读的装配函数。
- `orchestration/evidence_projection.py` 承载无副作用的义务、证据图、输入完整性和上下文投影。
- `orchestration/scenario_execution.py` 承载日志、API 和应急演练的离线确定性执行；它没有模型、工具或图路由权限。
- `orchestrator.py` 为旧私有调用保留薄委托，规模从约 4,760 行降至约 4,216 行。

这些迁移没有改变公共 Schema 或 HTTP 路径。后续继续按同一模式迁移 planning、execution 和
completion，禁止通过大型 Mixin 共享整个 Orchestrator 状态。

## 目标代码结构

```text
secmind/
  api.py                    # 只装配应用，不实现领域逻辑
  api_system.py             # 运行状态、readiness、上传
  api_runs.py               # run 命令与查询
  api_catalogs.py           # 能力与策略目录

  orchestration/
    graph.py                # LangGraph 拓扑和确定性路由
    lifecycle.py            # start/resume/recover
    intake.py               # ingest、parse、classify、context
    planning.py             # strategy、plan、contract
    execution.py            # schedule、worker、reduce
    verification.py         # claims、evidence、supplement
    completion.py           # quiet snapshot、双门禁、terminal receipt
    evidence_projection.py  # 已迁移：纯证据/完成投影
    scenario_execution.py   # 已迁移：离线确定性场景执行

  execution/
    broker.py               # 唯一工具执行协议
    registry.py             # Manifest 与 JSON Schema
    adapters.py             # 本地工具适配器
    sandbox_tools.py        # Runner JSON 工具适配器

  persistence/
    models.py               # ORM 映射；不包含业务决策
    control_plane.py        # CAS、fence、approval、invocation
    investigation.py       # evidence、receipt、mailbox
    replay.py               # replay/read-model 查询

  contracts/
    task.py
    planning.py
    execution.py
    evidence.py
    reporting.py
    __init__.py             # 明确 re-export 公共 1.6 类型

  prompting/
    ...                     # 选择、编译、质量控制代码
    assets/                 # 大段声明式 guidance，不塞入 Python 控制流
```

目录是职责地图，不是为了制造更多文件。最终目标是生产模块约 85–95 个；迁移期允许短暂增加，
待兼容周期结束后删除旧 façade 和重复适配器。文件数不是发布门槛，职责清晰和变更影响范围才是。

## 重构规则

### 1. façade 只做装配

`api.py`、未来的 `orchestrator.py` 和公共 `schemas.py` 可以保留原导入路径，但不得继续加入新业务分支。
它们只创建依赖、调用协作者、转换返回值。

### 2. 使用组合，不使用大型 Mixin

不要把 `SecMindOrchestrator` 拆成多个通过多继承共享 `self` 的 Mixin。每组节点使用显式协作者：

```python
completion = CompletionWorkflow(
    ledger=ledger,
    broker=broker,
    investigation_store=investigation_store,
)
result = await completion.evaluate(state, authority)
```

协作者输入和输出必须是明确类型，不能获得整个 Orchestrator 对象。

### 3. 注释解释“为什么”

必须写说明的地方：

- fence、CAS、幂等键和事务边界；
- 为什么必须先持久化再发布事件；
- 为什么某类 evidence 不能支持某种 claim；
- 风险不能被模型降低的规则；
- crash/replay 下看似重复但不能删除的步骤。

不应写注释的地方：简单赋值、明显循环、类型已经表达清楚的参数。

### 4. 数据与控制流分开

提示词正文、规则目录、工具 manifest 和静态映射属于版本化资源。Python 代码负责加载、验证和选择，
不继续扩大千行常量文件。资源必须带 digest 和 schema 校验，避免把可读性换成不可控配置。

### 5. 兼容迁移

- 公共 1.6 类型继续从 `secmind.schemas` re-export。
- API 路径、operation ID、响应结构和事件顺序保持不变。
- 每次只迁移一个职责组；旧实现变成不含业务逻辑的 façade。
- 兼容入口至少保留一个版本，并在删除前搜索仓库内外使用点。

## 实施批次

### R1：API 装配层（已开始）

1. 系统与目录端点迁出 `create_app()`（已完成）。
2. 将 run 查询和 run 命令迁到 `api_runs.py`（已完成）。
3. `create_app()` 降到 150 行以内（已完成）。
4. 以 OpenAPI golden snapshot 和 API 测试证明零契约变化。

### R2：Orchestrator 瘦身

1. 冻结 `_build_graph()` 的节点名和边集合快照。
2. 先迁移无副作用的 evidence/context helpers（证据投影已完成）。
3. 再迁移 schedule/worker/reducer，并保持 `WorkItem`、`StepPatch` 不变。
4. 最后迁移 completion；双门禁、quiet snapshot 和 receipt 必须整体移动，不能拆散。
5. `orchestrator.py` 最终只保留依赖装配、图注册和四个公共生命周期方法，目标不超过 1,200 行。

### R3：工具执行层

1. 将 `ToolRegistry`、`ToolBroker` 和具体 adapters 分开。
2. Broker 仍是唯一入口，不为兼容重新暴露 `invoke()`。
3. 将策略、审批、invocation、sandbox、artifact、ledger 写成有名称的阶段函数。
4. `execute()` 目标不超过 80 行，每个阶段独立测试。

### R4：持久化层

1. 提取 ORM 映射，保持 Alembic metadata 和表名不变。
2. 按 control-plane、investigation、read-model 分事务服务。
3. 同一 run 的锁域、fence 和 outbox 原子性必须继续由一个 Unit of Work 保证。
4. 禁止创建“通用 repository”隐藏事务语义。

### R5：契约与提示资源

1. 按领域拆公共模型，`schemas.py` 只 re-export。
2. 将 lifecycle guidance 迁到带 schema/digest 的资源文件。
3. 删除已过兼容期的 10–30 行转发模块和重复 helper。
4. 重新生成 OpenAPI、公共 Schema 和 prompt catalog 快照。

## 可维护性门槛

新代码应遵守：

- 普通函数建议不超过 60 行，状态机/事务函数硬上限 100 行；
- 普通模块建议不超过 500 行，声明式资源 loader 不超过 300 行；
- 公共类、公共函数和安全边界必须有 docstring；
- 禁止新增超过 8 个直接依赖的构造函数，改用显式依赖对象；
- 禁止在 API、Agent 或 Orchestrator 中直接执行 subprocess/Docker；
- 禁止通过复制粘贴创建第二套风险、预算、证据或幂等规则；
- 每次结构迁移必须通过 Ruff、Mypy、相关领域测试和契约快照。

这些门槛应先以报告模式观察，再对新增代码强制；不能因为旧债务一次性阻断所有开发。

## 维护者快速入口

| 想修改的内容 | 首先阅读 |
|---|---|
| API 启动、认证、OpenAPI | `api.py` |
| readiness、metrics、upload | `api_system.py` |
| 工具/Skill/策略查询 | `api_catalogs.py` |
| 图节点顺序和恢复路径 | `orchestrator.py::_build_graph` |
| 工具权限和执行 | `tools.py::ToolBroker` |
| run lease/fence | `coordinator.py` |
| 原子控制面写入 | `unit_of_work.py` |
| evidence/receipt/mailbox | `investigation/store.py` |
| 公共 JSON 类型 | `schemas.py` |
| Prompt 选择与编译 | `prompting/selector.py`、`prompting/compiler.py` |

任何修改如果同时跨越三个以上区域，应先定义契约或拆成多个小变更，而不是继续向 façade 添加条件分支。
