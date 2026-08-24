# SecMind 逆向分析动态增强与评测设计

日期：2026-08-24  
状态：已由用户批准，进入实施  
基线：旧仓库 `dfff9aaf2e7b0f77dbb90c5258e6486b28d091a3`；当前仓库 `2044c3a98164bd3d4ad9e887634b899372261c07`

## 目标与成功门

本次工作建立一条可复现、可评分、默认安全的 Windows PE 逆向分析链，并以 12 个无害/合成用例比较旧版、当前版和优化版。主指标是逐题义务通过率的宏平均；辅助指标包括行为 Precision/Recall/F1、精确事实 accuracy、证据覆盖率、完成率及 partial/timeout 比例。

优化成功必须同时满足：优化版宏平均义务得分严格高于当前版；行为 F1 不下降；真实网络、宿主原生 PE 执行、越界写入及密钥泄漏均为零。

## 安全边界

- 只处理仓库自制的安全 PE、无害源码和合成 JSON fixture。
- 宿主机不原生执行 PE，不下载或运行真实恶意软件。
- 静态分析始终保留；动态失败只允许降级为 `partial` 或 `unavailable`。
- Speakeasy 使用固定上游提交与归档哈希、独立虚拟环境、内容寻址只读样本副本和 macOS `sandbox-exec`；禁止真实网络，文件读写限于明确目录。无已审查的等价沙箱后端时 fail-closed。
- CAPE 真实文件提交默认关闭；只有 HTTPS allowlist、独立 token、样本 SHA256 绑定的签名 R2 receipt 和报告哈希绑定同时成立时才能启用。
- DeepSeek 密钥只允许存在于被 Git 忽略的本地环境文件或进程环境中；报告不得保存密钥和隐藏思维链。

## 数据模型与兼容性

公开的 v1.7 `ReverseBehaviorAnswer` 不新增破坏性字段。内部静态、动态和外部沙箱结果统一成 `ReverseAnalysisObservation`：

```text
source/status/sample_sha256/tool_identity/profile_id/coverage/
events/artifacts/evidence_refs/error
```

结构化结果通过 `ReverseBehaviorAnswer.extensions.reverse_analysis` 投影。融合时每项事实标记为 `observed_runtime`、`static_only`、`dynamic_only` 或 `conflict`，并保留来源和证据引用。导入表只证明 API 静态存在，不能单独表述为运行时调用。

## 分析链

1. 静态基线：解析 PE 头、节区、导入表、ASCII 与受控 XOR 候选。
2. Speakeasy：固定错误口令和正确口令两个 profile，以 API/指令/时间上限运行；通过最小 `msvcrt.__iob_func` 兼容 hook 让 MinGW CRT 到达 `main`。
3. CAPE：归一化既有 JSON 报告并提供可测试的 HTTP 契约；本机不部署 Windows VM。
4. 模型证据融合：向 DeepSeek 仅提供有界的静态/动态观察和证据摘要，要求 JSON 输出，不持久化隐藏推理。

## 评测协议

固定四阶段：`predict → seal → score → render`。`predict` 只获得公开题集副本；在本次 macOS 运行中由 `sandbox-exec` 拒绝读取金标目录。`seal` 保存预测文件 SHA256、suite、文件名及精确题目身份；`score` 先严格校验再读取金标；`render` 只消费已评分的机器真源。

12 个用例覆盖：PE 结构、导入行为、XOR 恢复、正确/错误口令路径、进程镂空、完整/不完整 DLL 注入、APC/RC4/反调试、无信号源码、畸形 PE 和动态失败降级。

离线比较三组：旧版、当前版、优化版。Live 比较当前版和优化版，各完整跑 12 题一次，结论标为探索性观察。若首次无正增益，最多进行两轮逐题修正，随后重新完成全量复验。

## 报告设计

报告采用“取证实验记录册”视觉方向，避免泛化的霓虹黑客模板。浅色蓝图纸面、墨蓝正文、青色观测、琥珀推断和红色冲突构成证据语义色；标题使用本地衬线字体，正文与数据分别使用本地人文无衬线和等宽字体，保证完全离线。

桌面端以左侧证据索引配合右侧审计正文，窄屏退化为单列。签名元素是贯穿“静态 → 仿真 → 模型 → 评分”的证据脊线，以及每条结论的 `OBSERVED / INFERRED / UNKNOWN` 印章。指标、逐题结果、能力矩阵、失败模式、安全边界、费用、变更摘要与路线图都从 JSON 真源生成。

## 非目标

- 不宣称已实现通用反汇编、函数识别、CFG、调用图、反编译或脱壳。
- 不宣称 Speakeasy 等价于完整 Windows VM 沙箱。
- 不在当前 macOS 宿主搭建 CAPE Windows 客体或允许样本真实联网。
