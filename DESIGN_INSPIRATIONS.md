# SecMind 设计启发与独立实现边界

本文件记录影响 SecMind 架构设计的理念与行为规格。它不是第三方代码清单，
也不表示下列项目被打包、链接、复制或作为运行时依赖使用。实际进入仓库和
发行物的第三方组件仅记录在 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

## OMO / oh-my-openagent

**代码来源声明：本仓库未复制、移植或改编 OMO / oh-my-openagent 源代码。** SecMind 仅吸收
通用理念与行为规格，并以自身 Python/Pydantic/PostgreSQL/LangGraph 契约和测试独立实现；
因设计人员阅读过本地快照，本声明不主张 strict clean-room implementation。

v0.6 的认知内核设计研究了一个本地 OMO 源码快照，主要吸收以下通用理念：

- 将意图分析、计划编写、安全审查和执行协调分离；
- 用 `TASK / GOAL / STOP WHEN / EVIDENCE` 描述可判定的工作合同；
- 使用有界委派、上下文续接和独立反证降低无效重复与确认偏差；
- 将完成条件拆成逐项义务，并要求可复核的 QA Evidence Pack；
- 区分消息投递、处理、领域交付和独立验证。

SecMind 对这些理念进行了独立的 Python/Pydantic/PostgreSQL/LangGraph 实现设计，
并增加了自身的安全与事务约束：lease/fence/CAS、PDP、Atomic Tool Broker、
隔离 Runner、Evidence/Outcome Contract、预算结算、RecoveryCommand、
CompletionReceipt 和哈希账本。

明确边界：

- OMO、Bun、Node 控制面和 OpenCode SDK 不是 SecMind 的运行时、构建依赖或发行物组成部分；
- 不复制 OMO 的 team-core、delegate-core、Prompt、Skill、rules-engine 或后台任务实现；
- 正式比赛和公开仓库的 OMO SUL 源码复制清单固定为 `copied_files: []`；
- 本地研究快照不含可验证的 `.git` 元数据，不能声称已确认其上游 tag 或 commit；
- 设计人员已阅读本地源码，因此使用“基于理念和行为规格的独立实现”，不使用严格的
  “clean-room implementation”表述；
- 本地快照中的自由 mailbox、文件状态真源、Prompt 自唤醒、宽权限工具执行、无限续接和
  高于 5.4 的模型配置均不进入 SecMind。

详细来源边界见 [OMO provenance manifest](docs/provenance/omo.yaml) 和
[ADR-0601](docs/adr/ADR-0601-omo-inspired-independent-cognition.md)。v0.6 的独立实现落点与当前
集成状态见 [架构收束与 ADR-0602—0614](docs/v0.6-trusted-investigation-architecture.md)。

## SecMind 既有架构演进

v0.6 不推倒 v0.3–v0.5 的可信控制面。以下已有能力继续作为设计基础：

- PostgreSQL Run Queue、lease/fence/CAS 和 Checkpoint；
- Tool Broker、PDP、审批、ArtifactStore 与内容哈希；
- DAG fan-out/fan-in、Evidence Graph、Verifier、Completion Gate；
- Outbox、哈希账本、Replay、离线模型模式和 5.4 成本硬闸。

认知 Agent 的建议、消息和计划不得绕过这些确定性边界。
