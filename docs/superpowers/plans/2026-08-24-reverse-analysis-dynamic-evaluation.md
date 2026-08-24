# SecMind 逆向分析动态增强与评测实施计划

> 依据已批准设计执行。所有行为修改遵循测试先行；任何完成声明前必须重新运行验证命令并检查原始输出。

## 1. 基线封存

- 记录旧版、当前版 commit、平台、Python、依赖锁、Prompt/预算和安全策略。
- 建立 12 题公共 manifest 与独立 gold；修正安全样本的实际 SHA256。
- 在行为修改前生成并封存旧版与当前版预测，计算文件哈希。

## 2. 静态分析修复

- 先添加失败测试：工具场景、PE 边界、XOR 排序/去噪、导入存在与运行时调用区分、详细事实投影。
- 实现最小修复并运行相关测试。
- 将静态结果规范化为 `ReverseAnalysisObservation`，保持 v1.7 外部契约兼容。

## 3. Speakeasy 动态仿真

- 固定上游 commit `b364d53ce9364e1f8aa898b9ed53597be39b23cb` 和归档 SHA256 `8ea18dd8a3967a39c58595ce0de65db4541f85db220e23d8053818bea7dfd3e7`。
- 先测试输入白名单、路径逃逸、超时、输出上限、unsupported API、双 profile、CRT hook 和网络禁止。
- 实现独立工具环境 bootstrap、`sandbox-exec` runner、最小 `__iob_func` hook 与有界报告归一化。
- 将动态失败作为 partial/unavailable 与静态观察共同投影。

## 4. CAPE 契约

- 先用 `httpx.MockTransport` 覆盖提交、轮询、报告导入、鉴权失败和脱敏。
- 实现 JSON 归一化、HTTPS/host allowlist、默认禁用提交、R2 审批和报告哈希绑定。
- 只交付 fixture 与接口，不在本机部署 Windows 沙箱。

## 5. 四阶段评测

- 测试 `predict` 不可读金标、`score` 必须校验 seal、指标计算和安全门。
- 实现 12 题离线预测、封存、评分与 HTML 渲染入口。
- 生成旧版、当前版、优化版结果及 JSON/CSV/Markdown 产物。

## 6. DeepSeek 配对 Live

- 本地环境切换到 `https://api.deepseek.com` 和 `deepseek-v4-flash`，thinking enabled、reasoning effort high、JSON 输出。
- 记录 API 回执 ID、token、延迟、重试和费用估算；不保存密钥或隐藏思维链。
- 当前版与优化版各完整执行 12 题；必要时最多两轮定向修正，最后全量复验。

## 7. 报告与文档

- 生成自包含 HTML、`metrics.json`、`case-results.csv`、`run-manifest.json`、原始与归一化报告。
- 纠正已有文档中无代码依据的 Capstone、函数/基本块、CFG、调用图及依赖声明。
- 浏览器检查桌面/窄屏、表格溢出、展开项、离线加载和 JSON 指标一致性。

## 8. 完整验证和审查

- 运行逆向专项测试、完整非 integration 测试、Ruff、Mypy、compileall 与 `git diff --check`。
- 核验零真实网络、零宿主 PE 执行、零目标写入、零密钥泄漏。
- 请求独立代码审查，处理发现后再给出分支完成选项。

