# What was observed

## 版本和仓库

- v0.6 分支从 commit `b978982971b4ca5993ccc2d9f2b2a2878ae6c0c9` 开始；
- Python 包版本为 `0.5.0b1`，用户可见版本为 `0.5.0-beta.1`；
- 公共 Schema 为 `1.4`；
- Alembic head 为 `0006_v05_governed_scenarios`；
- 这是一份 v0.6 开工基线，不是 Schema 1.5 或 v0.6 功能完成证据。

## 质量和成本

- 已提交基线审计记录本地 Ruff、Mypy、Bandit、离线非 integration 测试和构建通过；
- branch coverage 约 91%；
- CI 基线报告为绿色；
- 测试模式为 offline，真实 provider 请求和模型费用为 0；
- 模型硬上限为 5.4。

## 环境限制

- 当前 Windows 主机找不到 Docker CLI；
- 因此本地没有重新证明 Compose、独立 rootless daemon、真实工具镜像或容器清理；
- GitHub Docker job 的绿色状态不能替代正式 Linux 独立 rootless 发布证据。

## 工作区保护

`docs/external-project-deep-integration-report.md` 在开工时是未跟踪的既有文档。它没有被
读取为 WP30 权威来源、没有被修改，也没有纳入本 Evidence Pack 的完成声明。

## 来源治理

OMO 本地快照缺少可验证 Git 元数据；只记录观察到的本地 package version 和许可证标识，
不猜测 tag、commit 或 archive hash。SecMind 只借鉴理念和行为规格，OMO SUL
`copied_files` 保持空列表。
