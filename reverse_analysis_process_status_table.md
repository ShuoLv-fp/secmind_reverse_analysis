# 逆向分析环节状态表

| 环节 | 状态 | API 交付中的作用与边界 |
| --- | --- | --- |
| 样本接收、哈希与工作区限制 | 已实现 | 封存证据绑定 SHA256 并拒绝路径逃逸。 |
| PE 结构解析 | 已实现（受限） | 头、架构、入口点、节区、导入和部分安全特征可作为证据。 |
| 字符串与 XOR | 部分实现 | ASCII 与单字节 XOR 启发式；不等同于通用配置恢复。 |
| 源码行为规则 | 已实现（限题集） | 完整 API 链可作为注入、RC4、Native API、反调试的证据。 |
| Speakeasy API 仿真 | 已实现（受限） | 固定无害样本和 profile；不是宿主原生执行或 Windows VM。 |
| CAPE 沙箱接口 | 部分实现 | JSON 归一化和受控契约；真实提交默认关闭，本机无 Windows 客体。 |
| 反汇编、函数、CFG、调用图 | 未实现 | 不在最终报告中宣称。 |
| 参数/数据流、反编译、脱壳 | 未实现 | 不在最终报告中宣称。 |
| ELF、Mach-O、APK | 未实现 | 当前链路聚焦 PE 和合成源码。 |
| 网络/内存监控 | 未实现 | 没有沙箱客体、抓包或内存取证设施。 |
| DeepSeek API 业务分析 | 已实现并交付 | 2026-08-24/2026-08-25 各完成 48 槽位（2 臂 × 12 题 × 2 重复）真实 DeepSeek API 独立运行；密钥仅经进程环境注入，运行树 0 泄漏。可靠性优化后 v3（2026-08-25-reliability-v3）48/48 槽位全部产出真实输出（40 completed + 8 partial），0 传输失败。 |
| API-only 评分与总览 | 已实现并交付 | 后封存评分（deepseek_api_score）与全量 48 槽位总览发布到 `docs/reports/reverse-analysis-deepseek-api-2026-08-25` 与 `docs/reports/reverse-analysis-deepseek-api-2026-08-25-v3`（优化后），含版本间比较、重复稳定性、证据账本；336 件产物经 seal/Inventory/HTML 策略全量校验。 |
| 传输失败重试与退避 | 已实现 | MODEL_GATEWAY_ERROR（提供方传输故障）纳入 `run_api_slot` 可重试集，尝试间指数退避 5s→30s；槽位尝试上限 3→4，每次含最多 3 次 HTTP 级重试。v2 的 20 个 MODEL_GATEWAY_ERROR 与 3 个 ORCHESTRATION_SLOT_FAILURE 经诊断确认为瞬时 DeepSeek API 故障窗口，v3 重跑 0 复发。 |
| 历史展示隔离门 | 已执行 | 旧 audit 展示（2026-08-24 两个目标）已通过删除门签发、可恢复同父隔离（`.secmind-quarantine-*`）、工作区隔离收据重绑定与最终化收据写入；v3 交付同样完成完整删除门生命周期；无自动清除。 |

最终概览的结论只来自 DeepSeek API 报告。工具和静态/仿真结果始终标作证据来源；DeepSeek
控制面网络与样本/工具安全网络计数分开呈现。
