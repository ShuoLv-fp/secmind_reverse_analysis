# SecMind 逆向分析功能结论

48 份独立的 DeepSeek API 业务报告是最终可展示结论的目标交付：12 个安全题目、`current`/
`optimized` 两臂、每臂每题两次完全独立重复。该真实 API 矩阵尚未执行；当前仅实现单 slot、
评分绑定与渲染/可恢复隔离门代码，不能提前宣称已有最终结论或已清除历史目录。

本地静态解析、Speakeasy 仿真和 CAPE fixture 是 API 提示的封存证据，不是最终评分结论。
概览只汇总已 seal 的 API 报告，展示臂间比较和两次重复稳定性；任何 `partial` 或
`unavailable` 都显式保留为需人工处置的报告。

能力边界保持保守：项目可提供 PE 结构/导入/字符串/XOR 启发式、限题集源码行为规则和
受限 API 仿真证据；不能声称宿主原生 PE 执行、完整 Windows VM、通用反汇编、函数/CFG/
调用图、反编译、脱壳、ELF/Mach-O/APK 分析、内存取证或网络监控。

DeepSeek API 控制面流量单独列示，不计入被分析样本或本地工具的真实网络字段。删除任何
历史展示或本地评分目录前，必须获得验证 48 个 slot、336 个 artifact、全部 seal、精确
密钥零命中和 API 比较存在性的 quarantine-gate binding receipt；它不提供自动删除。
