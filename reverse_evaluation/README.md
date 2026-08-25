# SecMind DeepSeek API 逆向评测

最终交付只接受 DeepSeek API 运行结果。Task 8 已完成 48 次独立运行、seal、评分、
无网络验证与发布；交付目录为
`docs/reports/reverse-analysis-deepseek-api-2026-08-24/`。

本地 PE 解析、Speakeasy 仿真和 CAPE fixture 只用于生成受限证据。它们不会在最终
概览中成为与 DeepSeek 并列的结论或评分来源。

## 运行边界

- 仅分析仓库自制无害样本与合成 fixture；不下载或执行真实恶意软件。
- 每个 API slot 只读取自己的题目和已 seal 的同臂证据，不读取 gold 或另一重复的输出。
- 评分在 48 个 seal 均通过后才读取 `gold/expected.json`。
- `unavailable` 也是一份完整的业务报告，不得被当作缺失或成功。
- DeepSeek 控制面 API 流量（请求、Token、延迟、重试、费用）与样本/工具真实网络字段分开核算。
- 单次报告明确证据边界；Speakeasy 不是宿主原生 PE 执行，CAPE 接口不是本机 Windows VM。

## 交付结构

`api_double_run.py` 的 `preflight`、`run`、`verify`、`score` 和 `render` 已用于该交付。
交付目录包含：

- `index.html` / `index.md`：仅 DeepSeek API 的总览、12×4 证据账本、失败、稳定性和人类决策建议。
- `api-metrics.json` / `api-case-results.csv`：48 个 seal 绑定的 API 指标与逐运行得分。
- `run-manifest.json` / `artifact-inventory.json`：题集身份和 336 个必需 artifact 的哈希清单。
- `reports/{current,optimized}/run-{1,2}/{case}/`：每个逻辑运行的七件套。
- `deletion-gate-receipt.json`：公开、工作区相对路径的删除门投影与绑定摘要。
- `quarantine-finalization-receipt.json`：公开删除门、局部可恢复隔离回执、336 件清单和评分回执的最终绑定。

最终概览不含历史臂或本地评分表。两处获准历史目录已同父目录可恢复隔离；局部
`.secmind-quarantine-receipt.json` 保留原位置到隔离位置、设备/inode 和树摘要，工作流不提供自动清除。

## 已实现与未实现能力

可作为证据的能力包括 PE 头/节区/导入、ASCII/XOR 启发式、限题集的源码 API 链规则、固定 profile 的 Speakeasy API 仿真，以及 CAPE JSON 归一化/受控 HTTP 契约。未实现或不得宣称的能力包括主项目 Capstone 反汇编、通用函数识别、CFG/调用图、参数/数据流、反编译、脱壳、ELF/Mach-O/APK 解析、完整 Windows VM、网络抓包和内存取证。
