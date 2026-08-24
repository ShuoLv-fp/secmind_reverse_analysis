# SecMind 逆向分析功能结论

权威、可展示版本见 [研发审计 HTML](docs/reports/reverse-analysis-audit-2026-08-24/report.html)，机器真值见同目录的 `metrics.json`、`case-results.csv` 和 `run-manifest.json`。

## 已被代码与测试证明

- PE：DOS/NT/Optional Header、架构、入口点、节区、导入表、安全特征、ASCII 字符串和单字节 XOR 候选。
- 导入语义：明确标为 `static_presence`，不再把导入存在写成运行时调用。
- 源码规则：完整链识别进程镂空、DLL 注入、APC 注入、RC4 载荷、Native API 动态解析和调试端口检查；不完整链不升级为行为。
- 动态：对仓库固定 SHA256 的无害 PE 使用内容寻址只读副本和 Speakeasy 两个固定 profile 仿真错误/正确口令路径；父工具与 Agent 均复核样本哈希。动态臂由 macOS `sandbox-exec` 禁网，非 macOS 无等价后端时默认拒绝运行。
- 证据融合：静态与动态观察及降级信息进入 `ReverseBehaviorAnswer.extensions.reverse_analysis`，保持 v1.7 公开契约兼容；本题集 Agent 实际产生 `static_only/dynamic_only`，通用 helper 的 `observed_runtime/conflict` 分支仅有单元测试，尚无同名 Agent 投影。
- CAPE：报告归一化、HTTPS allowlist、独立 token、由审批方 Ed25519 私钥签发且绑定样本 SHA256/audience/过期时间/nonce 的 R2 receipt、进程内防重放、轮询和报告哈希绑定；真实提交默认关闭。
- 评测：12 题 `predict → seal → score → render`；预测使用公开题集副本，macOS 评分进程显式拒绝读取金标目录，seal 同时绑定预测 SHA256、suite、文件名、题目顺序和集合。

## 没有代码依据、不得宣称

- 主项目没有集成 Capstone 静态反汇编。
- 没有通用函数识别、基本块、CFG、调用图、参数/数据流或伪代码反编译。
- 没有 ELF、Mach-O、APK 解析器。
- 没有自动脱壳、完整内存取证或网络监控。
- 没有部署完整 CAPE Windows VM；Speakeasy API 仿真不能等同于真实沙箱。
- 不分析真实恶意软件，也不能证明未覆盖路径的运行行为。

## 本次题集结论

三组离线义务宏平均为：旧版 `0.514`、当前版 `0.750`、优化版 `1.000`；行为 F1 为 `0.706`、`0.706`、`1.000`；显式 exact-fact accuracy 为 `0.125`、`0.562`、`1.000`。PE 导入与 XOR 候选不再贡献运行行为分。三组安全字段完整、回执状态为 verified，宿主 PE 执行、真实网络、目标写入和序列化输出密钥 marker 计数均为零。

`1.000` 只表示优化版通过本次 12 题的义务检查，不表示通用逆向能力满分。DeepSeek V4 Flash 配对 Live 因本机缺少独立 DeepSeek 凭据而未执行，报告明确记录为 `blocked_missing_deepseek_credential`，没有用 Qwen 密钥或离线结果代替。
