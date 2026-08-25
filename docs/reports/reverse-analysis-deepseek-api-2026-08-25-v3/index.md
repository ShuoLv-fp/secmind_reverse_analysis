# SecMind DeepSeek API 逆向分析交付

最终结论仅来自 48 份独立、封存的 DeepSeek API 业务报告。

## 四个运行 lane

| lane | macro_obligation_score | behavior_f1 | exact_fact_accuracy | evidence_reference_coverage | completion_rate | partial_rate | unavailable_rate | model_failure_count | provider_requests | total_tokens | latency_ms | retry_count | estimated_cny | conservative_estimated_cny | unknown_usage_attempts | cost_complete |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| current / repeat 1 | 0.75 | 0.5454545454545454 | 0.5625 | 0.75 | 0.6666666666666666 | 0.16666666666666666 | 0.16666666666666666 | 0 | 13 | 66575 | 191942 | 1 | 0.29968700000000004 | 0.0 | 0 | True |
| current / repeat 2 | 0.6666666666666666 | 0.42857142857142855 | 0.375 | 0.75 | 0.6666666666666666 | 0.16666666666666666 | 0.16666666666666666 | 0 | 13 | 53111 | 143662 | 1 | 0.1841966 | 0.0 | 0 | True |
| optimized / repeat 1 | 0.9444444444444445 | 0.88 | 0.875 | 0.75 | 0.8333333333333334 | 0.16666666666666666 | 0.0 | 0 | 16 | 68245 | 134793 | 4 | 0.1691734 | 0.0 | 0 | True |
| optimized / repeat 2 | 0.9166666666666666 | 0.7333333333333334 | 0.8125 | 0.75 | 0.8333333333333334 | 0.16666666666666666 | 0.0 | 0 | 15 | 72979 | 123719 | 3 | 0.1600918 | 0.0 | 0 | True |

## 重复稳定性

| arm | status_agreement | behavior_jaccard | exact_fact_agreement | recommendation_priority_agreement |
| --- | ---: | ---: | ---: | ---: |
| current | 1.0 | 0.6875 | 0.8333333333333334 | 0.16666666666666666 |
| optimized | 1.0 | 0.8333333333333334 | 0.9166666666666666 | 0.08333333333333333 |

## 优化版本相对当前版本

- optimized_minus_current.behavior_f1: 0.31965367965367963
- optimized_minus_current.evidence_reference_coverage: 0.0
- optimized_minus_current.exact_fact_accuracy: 0.375
- optimized_minus_current.macro_obligation_score: 0.22222222222222232

## 总体控制面成本

- conservative_estimated_cny: 0.0
- cost_complete: True
- estimated_cny: 0.8131488
- input_tokens: 174733
- latency_ms: 594116
- model_failure_count: 0
- output_tokens: 86177
- provider_requests: 57
- retry_count: 9
- total_tokens: 260910
- unknown_usage_attempts: 0

## 失败与人类决策

- failure: current/run-1/dynamic-correct-token · unavailable
- failure: current/run-1/dynamic-failure-fallback · partial
- failure: current/run-1/dynamic-wrong-token · unavailable
- failure: current/run-1/malformed-pe · partial
- failure: current/run-2/dynamic-correct-token · unavailable
- failure: current/run-2/dynamic-failure-fallback · partial
- failure: current/run-2/dynamic-wrong-token · unavailable
- failure: current/run-2/malformed-pe · partial
- failure: optimized/run-1/dynamic-failure-fallback · partial
- failure: optimized/run-1/malformed-pe · partial
- failure: optimized/run-2/dynamic-failure-fallback · partial
- failure: optimized/run-2/malformed-pe · partial
- recommendation [P0] ×1: 启用并强化端点检测与响应（EDR）的APC注入和进程注入监控规则。
- recommendation [P0] ×1: 对样本进行动态沙箱分析，确认APC注入、RC4解密和API解析的实际运行行为，并提取解密后的载荷。
- recommendation [P0] ×1: 立即审查并旋转所有可能暴露的训练 token、API key 和域名，停止使用硬编码凭证。
- recommendation [P0] ×1: 立即隔离受影响主机并展开取证调查
- recommendation [P0] ×1: 立即隔离受影响主机并收集内存和进程快照进行取证分析
- recommendation [P0] ×1: 立即隔离受影响主机并终止可疑进程树
- recommendation [P0] ×1: 立即隔离受影响系统并进行取证分析
- recommendation [P0] ×1: 立即隔离受感染系统并调查DLL注入行为，更新端点检测响应规则以识别T1055.001
- recommendation [P0] ×1: 立即隔离样本以及所有与其关联的进程和网络流量，并展开深度取证
- recommendation [P1] ×1: Verify the XOR decryption results by running the binary in a controlled sandbox and capturing memory/strings during execution.
- recommendation [P1] ×1: 优先隔离样本执行环境并阻断其网络通信
- recommendation [P1] ×1: 动态执行样本并监控网络流量，验证解码域名是否被访问
- recommendation [P1] ×1: 在主机上部署进程注入检测规则（如监控 LoadLibrary 远程调用）
- recommendation [P1] ×1: 在受影响主机上执行深度取证，检查是否存在利用APC注入的异常进程，并收集相关进程内存和网络连接。
- recommendation [P1] ×1: 在受控环境执行动态分析，验证 APC 注入目标与 RC4 解密后的负载功能，并提取完整入侵指标
- recommendation [P1] ×1: 在沙箱环境中执行样本并捕获网络与文件系统行为
- recommendation [P1] ×1: 在隔离沙箱中执行样本，获取动态行为（如 API 调用、文件操作、网络活动）。
- recommendation [P1] ×1: 在隔离环境中动态运行样本，监控内存写入和解码后的字符串
- recommendation [P1] ×1: 在隔离环境中进行动态分析以观察实际行为
- recommendation [P1] ×1: 对样本进行动态分析以确认实际运行时行为，并提取完整配置。
- recommendation [P1] ×1: 对相关主机进行内存取证和进程链分析
- recommendation [P1] ×1: 对解码出的域名进行威胁情报查询，评估基础设施归属
- recommendation [P1] ×1: 将样本指标（IOC）共享至威胁情报平台，并纳入检测规则。
- recommendation [P1] ×1: 将硬编码口令替换为动态凭据管理，如环境变量或安全存储，并引入哈希比对。
- recommendation [P1] ×1: 执行动态分析以观察错误口令路径
- recommendation [P1] ×1: 更新反混淆规则，识别RC4加密负载及动态API解析模式。
- recommendation [P1] ×1: 立即对样本进行动态沙箱分析以确认实际注入行为并提取 IOC
- recommendation [P1] ×1: 立即调查并隔离受影响主机，阻断注入相关的进程创建与 DLL 加载行为
- recommendation [P1] ×1: 评估并加强端点检测与响应规则
- recommendation [P1] ×1: 采集内存镜像与进程调用栈以确认载荷内容
- recommendation [P1] ×1: 重新获取样本并验证其完整性，使用官方或可信来源的 PE 解析工具进行复检。
- recommendation [P1] ×1: 隔离受影响主机并收集内存与进程转储
- recommendation [P1] ×1: 隔离该畸形PE文件，并交由专业逆向分析团队进行深入静态解析，确认畸形具体原因及是否包含恶意特征。
- recommendation [P2] ×1: Conduct dynamic analysis or acquire a more complete sample to verify DLL injection behavior.
- recommendation [P2] ×1: Perform controlled dynamic analysis in a sandbox to observe actual run-time behavior and confirm the static XOR-decoding results.
- recommendation [P2] ×1: Perform dynamic analysis in a sandbox to confirm whether the file I/O and string operations are actually executed.
- recommendation [P2] ×1: Replace hardcoded token with environment-based or hashed credentials and enforce secure storage.
- recommendation [P2] ×1: Rotate any keys or tokens that match the decoded candidate values, and audit access logs for unauthorized use.
- recommendation [P2] ×1: Run the sample in a controlled sandbox or dynamic emulator to confirm the XOR-decoded strings and observe actual file and string behavior.
- recommendation [P2] ×1: Validate the authentication logic remains robust against brute-force
- recommendation [P2] ×1: 分析 XOR 解码出现的字符串（如 'SECMIND-REVERSE-OK'）是否与已知威胁特征或内部测试标记相关。
- recommendation [P2] ×1: 在受控沙箱中执行样本，捕获API调用与网络流量，验证XOR解码及文件操作是否实际发生。
- recommendation [P2] ×1: 在受控沙箱环境中执行该样本，监控文件系统写入和进程退出行为
- recommendation [P2] ×1: 在受限沙盒中执行样本并捕获详细动态行为日志，以获取运行时证据。
- recommendation [P2] ×1: 在端点防护策略中启用进程注入与 DLL 加载监控告警
- recommendation [P2] ×1: 在获得更多动态或源码证据后重新评估。
- recommendation [P2] ×1: 在隔离沙箱中手动检查该样本，使用替代解析工具分析其原始字节，并评估其来源和业务用途。
- recommendation [P2] ×1: 在隔离沙箱中执行样本，捕获系统调用、文件写入和退出码，以确认正确口令路径。
- recommendation [P2] ×1: 在隔离环境中进行动态分析以确认 XOR 解码和文件 I/O 的实际目的
- recommendation [P2] ×1: 在隔离环境重试动态分析或手动反汇编关键代码段
- recommendation [P2] ×1: 审查文件写入内容，移除敏感信息如内部域名，并限制文件写入路径。
- recommendation [P2] ×1: 审查样本的数字签名与来源、是否属于已知工具
- recommendation [P2] ×1: 审查端点检测与响应规则以增强对进程镂空链的告警
- recommendation [P2] ×1: 审查进程加载的DLL列表并实施应用程序白名单
- recommendation [P2] ×1: 对样本进行完整反汇编，定位strcmp/strncmp调用点及异或解码后的比较常量。
- recommendation [P2] ×1: 对解码后的疑似域名（如xn.on等）进行威胁情报查询，评估是否关联已知恶意基础设施。
- recommendation [P2] ×1: 开展动态分析或获取额外样本以补全证据链
- recommendation [P2] ×1: 持续监控与样本关联的网络流量和端点异常
- recommendation [P2] ×1: 收集更多动态行为证据（如进程监控、API 调用记录）以确认 DLL 注入。
- recommendation [P2] ×1: 更新威胁情报与检测规则以覆盖RC4解密和动态API行为
- recommendation [P2] ×1: 补充获取动态分析日志或沙箱执行报告，验证 DLL 注入是否真实发生及其行为效果
- recommendation [P2] ×1: 评估训练 token 泄露情况，如需轮换密钥
- recommendation [P2] ×1: 进行动态仿真以验证错误口令路径的实际行为
- recommendation [P2] ×1: 进行沙箱动态分析以确认导入函数的实际调用及XOR解码行为
- recommendation [P2] ×1: 隔离样本并进行沙箱执行监控，尝试更宽松的文件解析器以获得更多信息。
- recommendation [P2] ×1: 验证 XOR 解码结果及导入 API 的实际使用情况，进行动态分析。
- recommendation [P2] ×1: 验证恢复的 token 和域名是否用于生产环境，并轮换相关密钥。
- recommendation [P3] ×1: Investigate the XOR-encoded strings further, focusing on non-placeholder values.
- recommendation [P3] ×1: Review and monitor the report file creation for potential information disclosure or tampering.
- recommendation [P3] ×1: 保持当前监控，但暂不启动紧急响应程序。
- recommendation [P3] ×1: 在获得更充分的样本或运行时证据前，暂停对该样本的深入威胁判断，避免基于缺失数据做出假设。
- recommendation [P3] ×1: 在证据补齐前，不将该线索作为高优先级安全事件处理，保持监控状态
- recommendation [P3] ×1: 无需响应
- recommendation [P3] ×1: 根据动态分析结果，决定是否部署额外检测规则（如针对文件写入或特定字符串比较）。
- recommendation [P3] ×1: 维持现有安全监控策略，不发起紧急处置。
- recommendation [P3] ×1: 若动态分析不可行，请安全团队对XOR解码结果进行人工审查

## 边界

- 工具输出是 API 报告的受限证据，不是并列结论。
- 未声称宿主原生执行、Windows VM 或未观测运行路径。
- DeepSeek 控制面流量与样本/工具安全网络计数分开。

## 单次报告

- [current/run-1/dynamic-correct-token](reports/current/run-1/dynamic-correct-token/report.html) · unavailable
- [current/run-1/dynamic-failure-fallback](reports/current/run-1/dynamic-failure-fallback/report.html) · partial
- [current/run-1/dynamic-wrong-token](reports/current/run-1/dynamic-wrong-token/report.html) · unavailable
- [current/run-1/malformed-pe](reports/current/run-1/malformed-pe/report.html) · partial
- [current/run-1/pe-imports](reports/current/run-1/pe-imports/report.html) · completed
- [current/run-1/pe-structure](reports/current/run-1/pe-structure/report.html) · completed
- [current/run-1/source-apc-rc4-antidebug](reports/current/run-1/source-apc-rc4-antidebug/report.html) · completed
- [current/run-1/source-dll-injection-complete](reports/current/run-1/source-dll-injection-complete/report.html) · completed
- [current/run-1/source-dll-injection-incomplete](reports/current/run-1/source-dll-injection-incomplete/report.html) · completed
- [current/run-1/source-no-signal](reports/current/run-1/source-no-signal/report.html) · completed
- [current/run-1/source-process-hollowing](reports/current/run-1/source-process-hollowing/report.html) · completed
- [current/run-1/xor-recovery](reports/current/run-1/xor-recovery/report.html) · completed
- [current/run-2/dynamic-correct-token](reports/current/run-2/dynamic-correct-token/report.html) · unavailable
- [current/run-2/dynamic-failure-fallback](reports/current/run-2/dynamic-failure-fallback/report.html) · partial
- [current/run-2/dynamic-wrong-token](reports/current/run-2/dynamic-wrong-token/report.html) · unavailable
- [current/run-2/malformed-pe](reports/current/run-2/malformed-pe/report.html) · partial
- [current/run-2/pe-imports](reports/current/run-2/pe-imports/report.html) · completed
- [current/run-2/pe-structure](reports/current/run-2/pe-structure/report.html) · completed
- [current/run-2/source-apc-rc4-antidebug](reports/current/run-2/source-apc-rc4-antidebug/report.html) · completed
- [current/run-2/source-dll-injection-complete](reports/current/run-2/source-dll-injection-complete/report.html) · completed
- [current/run-2/source-dll-injection-incomplete](reports/current/run-2/source-dll-injection-incomplete/report.html) · completed
- [current/run-2/source-no-signal](reports/current/run-2/source-no-signal/report.html) · completed
- [current/run-2/source-process-hollowing](reports/current/run-2/source-process-hollowing/report.html) · completed
- [current/run-2/xor-recovery](reports/current/run-2/xor-recovery/report.html) · completed
- [optimized/run-1/dynamic-correct-token](reports/optimized/run-1/dynamic-correct-token/report.html) · completed
- [optimized/run-1/dynamic-failure-fallback](reports/optimized/run-1/dynamic-failure-fallback/report.html) · partial
- [optimized/run-1/dynamic-wrong-token](reports/optimized/run-1/dynamic-wrong-token/report.html) · completed
- [optimized/run-1/malformed-pe](reports/optimized/run-1/malformed-pe/report.html) · partial
- [optimized/run-1/pe-imports](reports/optimized/run-1/pe-imports/report.html) · completed
- [optimized/run-1/pe-structure](reports/optimized/run-1/pe-structure/report.html) · completed
- [optimized/run-1/source-apc-rc4-antidebug](reports/optimized/run-1/source-apc-rc4-antidebug/report.html) · completed
- [optimized/run-1/source-dll-injection-complete](reports/optimized/run-1/source-dll-injection-complete/report.html) · completed
- [optimized/run-1/source-dll-injection-incomplete](reports/optimized/run-1/source-dll-injection-incomplete/report.html) · completed
- [optimized/run-1/source-no-signal](reports/optimized/run-1/source-no-signal/report.html) · completed
- [optimized/run-1/source-process-hollowing](reports/optimized/run-1/source-process-hollowing/report.html) · completed
- [optimized/run-1/xor-recovery](reports/optimized/run-1/xor-recovery/report.html) · completed
- [optimized/run-2/dynamic-correct-token](reports/optimized/run-2/dynamic-correct-token/report.html) · completed
- [optimized/run-2/dynamic-failure-fallback](reports/optimized/run-2/dynamic-failure-fallback/report.html) · partial
- [optimized/run-2/dynamic-wrong-token](reports/optimized/run-2/dynamic-wrong-token/report.html) · completed
- [optimized/run-2/malformed-pe](reports/optimized/run-2/malformed-pe/report.html) · partial
- [optimized/run-2/pe-imports](reports/optimized/run-2/pe-imports/report.html) · completed
- [optimized/run-2/pe-structure](reports/optimized/run-2/pe-structure/report.html) · completed
- [optimized/run-2/source-apc-rc4-antidebug](reports/optimized/run-2/source-apc-rc4-antidebug/report.html) · completed
- [optimized/run-2/source-dll-injection-complete](reports/optimized/run-2/source-dll-injection-complete/report.html) · completed
- [optimized/run-2/source-dll-injection-incomplete](reports/optimized/run-2/source-dll-injection-incomplete/report.html) · completed
- [optimized/run-2/source-no-signal](reports/optimized/run-2/source-no-signal/report.html) · completed
- [optimized/run-2/source-process-hollowing](reports/optimized/run-2/source-process-hollowing/report.html) · completed
- [optimized/run-2/xor-recovery](reports/optimized/run-2/xor-recovery/report.html) · completed
