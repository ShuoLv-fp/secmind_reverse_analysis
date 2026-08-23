# Omitted and redacted

## 有意省略

- 没有包含 `.env`、API key、operator token、Runner ticket key 或数据库凭据；
- 没有保存完整环境变量、Git credential、SSH 配置或用户目录清单；
- 没有复制本地 OMO 源码、Prompt、Skill 或许可证全文；
- 没有纳入未跟踪的 `docs/external-project-deep-integration-report.md`；
- 没有下载或打包 GitHub Actions 原始日志；CI 绿色状态按已同步基线记录，不能替代日志归档；
- 没有伪造 Docker/rootless 输出；本地主机缺少 Docker CLI；
- 没有重新运行完整 Beta 测试矩阵，以免把共享工作区后续 v0.6 并行修改误当成 `b978982` 的结果。

## 剩余风险

- OMO 本地快照没有 Git provenance，未来若需要更细来源研究必须从官方来源固定 tag/SHA；
- 正式发布仍需锁文件 SBOM、逐组件许可证报告和容器镜像材料清单；
- CI 原始日志和正式 Linux rootless Harness 证据应在 WP37 QA Pack 中归档；
- 该 Pack 不覆盖 WP29 的恢复、Artifact、Completion 或预算修复。
