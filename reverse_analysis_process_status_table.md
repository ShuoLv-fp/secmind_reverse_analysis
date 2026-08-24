# 逆向分析环节状态表

| 环节 | 状态 | 当前证据与边界 |
| --- | --- | --- |
| 样本接收、哈希与工作区限制 | 已实现 | SHA256、不可变引用和路径逃逸拒绝均有代码/测试。 |
| 文件类型识别 | 部分实现 | 主链路聚焦 Windows PE 和源码；ELF、Mach-O、APK 未实现。 |
| PE 结构解析 | 已实现 | PE 头、架构、入口点、节区、导入与部分安全特征；不是完整 PE 取证器。 |
| 字符串与 XOR | 部分实现 | ASCII 和单字节 XOR 启发式；没有通用配置恢复、Base64/RC4/AES 解码链。 |
| 源码行为规则 | 已实现（限题集） | 完整 API 链可识别注入、RC4、Native API、反调试；规则外行为不可推断。 |
| 反汇编 | 未实现 | 主项目未集成 Capstone/反汇编器；Speakeasy 的传递依赖不算 Agent 静态能力。 |
| 函数、基本块、CFG、调用图 | 未实现 | 无主项目实现与测试证据。 |
| 参数和数据流 | 未实现 | 无跨指令、跨块或跨函数追踪。 |
| 反编译、符号恢复、脱壳 | 未实现 | 无伪代码、变量恢复或通用解包能力。 |
| Speakeasy API 仿真 | 已实现（受限） | 固定安全样本、内容寻址只读副本、父层哈希复核、固定双 profile、超时/指令/API 上限、macOS sandbox-exec 禁网；无等价沙箱时 fail-closed。 |
| 动态失败降级 | 已实现 | 动态失败只产生 `partial/unavailable`，静态事实和证据保留。 |
| CAPE 沙箱接口 | 部分实现 | JSON 归一化、Ed25519 样本/audience/过期时间/nonce 绑定的 R2 receipt、进程内防重放和 Mock HTTP 契约已测；真实提交默认关闭，无本地 Windows VM。 |
| 真实网络/内存监控 | 未实现 | 没有部署沙箱客体或抓包/内存采集设施。 |
| 证据融合 | 部分实现 | `ReverseAnalysisObservation` 投影到兼容扩展；本题集 Agent 实际产生 `static_only/dynamic_only`。通用 helper 可表达 runtime/conflict，但 Agent 尚未投影可比较的同名事实。 |
| 评分与报告 | 已实现 | 12 题、公开题集副本 + macOS 金标读隔离、严格 seal、fail-closed 安全回执、JSON/CSV/Markdown/自包含 HTML；Live 尚缺独立 DeepSeek 凭据。 |

完整逐题数据与外部工具矩阵见 [研发审计 HTML](docs/reports/reverse-analysis-audit-2026-08-24/report.html)。
