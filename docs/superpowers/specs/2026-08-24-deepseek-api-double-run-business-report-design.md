# SecMind DeepSeek API 双重复业务报告设计

## 目标

将逆向评测最终主线改为 DeepSeek API-only：current 与 optimized 两个实现版本分别对固定 12 题执行 2 次完全独立重复，共 48 个逻辑运行。每个逻辑运行生成一份独立、可审计、面向网络安全业务决策的 JSON、Markdown 和自包含 HTML 报告。旧离线评分与混合展示产物在新交付通过完整性门槛后删除；本地静态、Speakeasy 和 CAPE 仅作为只读证据采集层，不直接充当最终分析结论。

## 明确范围

- 评测矩阵固定为 `2 arms × 12 cases × 2 repeats = 48 logical runs`。
- arms 只包括 `current` 与 `optimized`；历史 `old` arm 不进入新 API 报告。
- 同一道题的 repeat 1 与 repeat 2 使用相同 Prompt 合同与相同封存证据，但 run ID、请求、模型上下文、输出、回执和 seal 完全独立，彼此不可读取。
- 每个逻辑运行只分析一道题，不使用跨题批量 Prompt。
- DeepSeek 调用失败时不得使用本地答案或其他模型补位；必须生成 `unavailable` 业务报告并明确失败对人工决策的影响。
- 不下载或执行真实恶意软件；样本范围仍为仓库自制安全 PE、合成源码和畸形 fixture。

## 方案选择

采用“单题独立 API 调用 + 确定性本地报告渲染”。DeepSeek 返回严格结构化的业务分析对象，本地代码只负责验证字段、保存脱敏回执、封存、评分和把同一结构渲染为 JSON/Markdown/HTML。没有采用二次模型改写，因为它会把 48 个逻辑运行扩展为约 96 次调用并增加证据漂移；没有采用批量十二题调用，因为它无法保证单题运行、回执和费用的独立归属。

## 架构与数据流

1. 从 `reverse_evaluation/evidence/deepseek-api-2026-08-24/{current,optimized}/` 读取封存工具证据。
2. 生成 48 个唯一 `ApiRunSlot`：`arm/case_id/repeat_id`。
3. 对每个槽位重新验证 evidence seal、suite、arm 与 case identity。
4. 只把该题 Prompt 和该题封存证据发送到 DeepSeek；金标路径不进入运行接口。
5. DeepSeek 返回 `SecurityBusinessReport` 结构；隐藏思维链既不请求也不保存。
6. 保存脱敏请求摘要、结构化响应、模型回执、业务报告和 SHA256 seal。
7. 48 份输出全部封存后，评分器读取金标，逐运行计算指标并汇总重复稳定性及 current/optimized API 均值。
8. 渲染 API-only 总览 HTML 和 48 份独立报告，完成安全与一致性检查。
9. 新交付满足删除门槛后，删除旧混合报告目录和旧离线评分产物。

## 运行与文件布局

封存证据：

```text
reverse_evaluation/evidence/deepseek-api-2026-08-24/
  current/predictions.json
  current/predictions.seal.json
  optimized/predictions.json
  optimized/predictions.seal.json
```

API 原始运行：

```text
reverse_evaluation/api_runs/2026-08-24/{arm}/run-{repeat_id}/{case_id}/
  request.json
  response.json
  receipt.json
  report.json
  report.md
  report.html
  seal.json
```

最终交付：

```text
docs/reports/reverse-analysis-deepseek-api-2026-08-24/
  index.html
  index.md
  api-metrics.json
  api-case-results.csv
  run-manifest.json
  reports/{arm}/run-{repeat_id}/{case_id}/report.{json,md,html}
  receipts/{arm}/run-{repeat_id}/{case_id}.json
```

## 单次业务报告契约

每份 `SecurityBusinessReport` 必须包含：

- `task_identity`：suite、arm、case、repeat、样本 SHA256 和模型身份。
- `execution_status`：`completed`、`partial` 或 `unavailable`。
- `executive_summary`：面向负责人、SOC/应急负责人或研发负责人的短摘要。
- `reverse_analysis`：逆向任务目标、分析方法、事实与事实语义边界。
- `findings`：发现标题、严重度、置信度、证据引用、业务影响和技术解释。
- `risk_assessment`：总体风险、影响面、可利用性/可操作性及紧迫度。
- `human_decision_recommendations`：建议动作、适用决策角色、优先级、理由和预期结果。
- `next_steps`：后续人工验证或安全处置步骤。
- `limitations` 与 `unknowns`：证据不足和不能下结论的范围。
- `evidence_refs`：只能引用该题封存证据中的引用。
- `model_receipt_ref`：指向脱敏回执，报告正文不包含密钥、Authorization 或隐藏思维链。

模型返回缺少任一必填业务字段时，该逻辑运行视为失败；渲染器仍生成一份 `unavailable` 报告，列出失败原因、对决策的影响和人工补救建议。

## 独立性与重试

- 每个槽位使用唯一 run ID、输出目录和逻辑调用 ID。
- repeat 2 的 Prompt、证据和运行上下文中不得出现 repeat 1 的响应、摘要、评分或文件路径。
- 网关内部重试属于同一逻辑运行，记录到该运行的 receipt，不计作额外重复。
- 运行输出不得因重试覆盖另一 repeat 或另一 case。
- 48 槽位身份清单在执行前封存；结束后必须精确匹配，不能缺失、重复或出现额外槽位。

## API 与凭据安全

- provider 固定为 `deepseek`。
- base URL 固定为 `https://api.deepseek.com`。
- planner/worker/fallback 固定为 `deepseek-v4-flash`。
- thinking enabled、reasoning effort high、structured output `json_object`。
- 独立凭据只从忽略的 `.env` 或进程环境读取，不进入命令行、报告、manifest、测试 fixture 或 Git。
- 保存请求/响应 SHA256、provider request ID、Token、延迟、重试、错误类型和费用估算；不保存隐藏思维链。
- 对全部 API 原始运行和最终交付执行密钥原值扫描。
- `real_network_requests=0` 仅指样本和逆向工具网络；获批 DeepSeek 控制面请求按模型回执单独统计。

## 评分与稳定性

金标只能在 48 份响应和报告 seal 完成后读取。评分输出包括：

- 每个逻辑运行的义务宏平均、行为 Precision/Recall/F1、精确事实准确率、证据引用覆盖率、完成/partial/unavailable 率。
- 每个 arm/repeat 的 12 题聚合。
- 每个 arm 两次重复的均值、最小值、最大值和离散程度。
- 同 arm 同题两次之间的状态一致率、行为集合 Jaccard、精确事实一致率和建议优先级一致率。
- current 与 optimized 的两次 API 均值差异；优化结论不得引用离线分数。
- 每个运行及汇总层的 Token、延迟、provider request 数、重试和估算人民币费用。

## API-only 总览报告

新总览 HTML 只展示 API 结果：48 槽位完整性、current/optimized 两次运行指标、重复稳定性、逐题报告索引、失败模式、能力边界、安全网络口径、Token/费用和修改摘要。不得出现 old/current/optimized 离线评分表，也不得把本地工具输出写成最终模型结论。工具证据可在单题报告中作为来源引用，并明确标记为 static evidence 或 emulated evidence。

## 删除与迁移

新交付验证通过后：

- 删除 `docs/reports/reverse-analysis-audit-2026-08-24/` 混合离线/API 报告。
- 删除 `reverse_evaluation/results/audit-2026-08-24/old/`。
- 将 `current/optimized` 的预测与 seal 迁移到 evidence 目录后，删除旧目录中的离线 metrics 和 case-results。
- 删除旧的单次 `live-current*`、`live-optimized*` 聚合产物，使用新的 48 槽位输出替代。
- 更新 `reverse_evaluation/README.md`、`reverse_functional_report.md` 和状态表，移除把离线评分作为最终结论的叙述。
- 保留题集、金标、静态/动态工具、CAPE/Speakeasy fixture、测试和封存证据。

## 删除门槛

只有以下条件全部满足才执行删除：

1. 48 个运行槽位均存在独立 `report.json`、`report.md`、`report.html` 和 `seal.json`。
2. 每个槽位都有独立 request identity 与 receipt；失败槽位也有明确的 unavailable 报告。
3. repeat 1/2 独立性检查通过。
4. 评分只发生在全部 seal 之后，汇总指标与逐题 CSV 一致。
5. API-only HTML 桌面/窄屏可读、表格局部滚动、无远程资源和控制台错误。
6. 逆向相关测试、完整非 integration 测试、Ruff、Mypy、compileall 和 `git diff --check` 通过。
7. DeepSeek 密钥原值在全部可交付与 Git 可见文件中的命中数为零。

## 测试策略

- MockTransport 验证 48 槽位、两重复隔离、官方 host/model、独立请求身份和金标不可见。
- 验证业务报告必填字段、非法 evidence ref、输出超限、API 错误和重试耗尽的 unavailable 报告。
- 验证 seal 对 arm/case/repeat/request/response/report 哈希的绑定。
- 验证评分器拒绝少于或多于 48 个槽位、重复槽位、未封存输出和提前读取金标。
- 验证每份 HTML/Markdown/JSON 的内容一致、无密钥、无隐藏思维链字段。
- 验证总览只包含 API 指标，不包含 offline/old 离线评分。
- 真实 DeepSeek 执行完成后核对 48 个逻辑运行、逐次回执、Token/费用和两次稳定性指标。

## 完成标准

完成意味着 48 个 API 逻辑运行已实际执行，每个运行都有单独成熟业务报告和 seal；API-only 总览与评分产物通过一致性、安全和浏览器验收；旧离线展示产物已按批准范围删除；文档只把本地工具描述为证据采集层；没有任何 API Key 或隐藏思维链进入交付物。
