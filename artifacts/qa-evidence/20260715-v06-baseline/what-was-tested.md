# What was tested

本 Evidence Pack 固定 v0.6 开工前的已验证 Beta 基线，并验证 WP30 来源治理文件的
可读取性和边界一致性。它不把已有 Beta 测试重新描述为 v0.6 功能完成。

## 已有基线验证

提交 `b978982` 的已提交审计记录表明以下本地检查均通过：

- Ruff format/check；
- Mypy（生产源码）；
- Bandit（`src`）；
- 非 integration 离线测试；
- branch coverage 约 91%，高于 90% 门槛；
- wheel/sdist 构建。

同步的 GitHub CI 基线报告为绿色，工作流覆盖 quality、PostgreSQL integration、
Docker Compose E2E、synthetic evaluation 和 secret scan。普通 CI 强制 offline，
不注入模型凭据。

## 本次 WP30 文档边界验证

- 当前 Git commit、包版本、Schema 和 migration head 与 manifest 一致；
- `docs/provenance/omo.yaml` 可被 YAML parser 读取；
- `manifest.json` 可被 JSON parser 读取；
- OMO provenance 明确 `copied_files: []`；
- README 只增加治理文档入口；
- 未修改 Schema、迁移、Orchestrator 或生产代码。

详细命令见 `commands.txt`。
