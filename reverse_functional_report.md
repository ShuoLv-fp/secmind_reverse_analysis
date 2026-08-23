# SecMind 逆向分析功能与题目结论报告

## 1. 报告范围

本报告基于当前仓库中的逆向实现、测试用例和 `safe-demo-v1` PE 样本整理，覆盖两条静态分析路径：

1. Windows PE 二进制静态分析：解析 PE 结构、导入表、代码入口、控制流、调用图、字符串和静态行为线索。
2. C/C++ 等文本源码的确定性逆向规则分析：识别完整的进程注入、载荷解密、动态 API 解析和反调试特征。

所有题目均为只读静态分析。模型不会启动样本、不会连接网络、不会修改注册表、不会创建进程，也不会执行解密逻辑。

“高置信度”表示静态输入中出现了完整且有区别度的 API/代码特征链，不表示样本在运行时一定执行了该行为。

需要特别说明：本报告中的“题目一”是仓库里实际存在的独立 PE 样本；后面的“验证用例”是 `tests/test_reverse_triage_v087.py` 在测试运行时临时构造的源码字节串，用于验证规则匹配、证据绑定和误报控制，并不是外部下载的恶意样本。

## 2. 题目一：safe-demo-v1 无害 PE 样本

### 题目目标

分析 `reverse_evaluation/fixtures/safe-demo-v1/build/reverse_demo.exe`，在不运行样本的前提下判断：

- 隐藏口令和测试域名是否经过编码；
- 是否读取命令行参数并进行比较；
- 是否创建本地结果文件；
- 是否存在网络访问、进程注入、提权或持久化行为。

### 模型实现的功能

- 识别 PE 格式、x86-64 架构、ImageBase、入口点、节区和 DLL 安全特征。
- 解析导入 DLL 和真实 API 名称。
- 从入口点、TLS 回调、x64 异常函数表和函数序言恢复代码入口。
- 使用 Capstone 对可执行节区进行有界递归反汇编。
- 识别函数、基本块、跳转、调用和交叉引用。
- 解析直接 IAT 调用以及“先加载 IAT 到寄存器、再 `call r12/rax`”的寄存器间接 API 调用。
- 提取 ASCII、UTF-16LE 和 XOR 候选字符串。
- 根据导入 API 生成文件 I/O、内存保护修改、延时和混淆等静态能力提示。

### 实现方式

- PE 解析和报告构建：`src/secmind/reverse_pe_analysis.py`。
- PE 工具封装：`src/secmind/tooling/builtin_reverse_pe.py`。
- 反汇编引擎：Capstone，受 `max_bytes` 和 `max_instructions` 预算限制。
- XOR 候选扫描：只扫描非执行节区，并将结果标记为启发式候选。
- 证据定位：记录样本 SHA256、指令地址、文件偏移和源文件引用。

### 观察结果

当前示例报告生成了以下统计：

```text
指令数：1024
调用数：84
跳转数：170
函数数：48
调用图边：63
代码根：181
可执行节区覆盖：1/1
TLS 回调：2
x64 异常函数：96
```

可以观察到：

- `strcmp`、`fopen`、`fprintf`、`fclose`、`puts` 等本地处理 API；
- `Sleep` 的寄存器间接调用，并提取到 `ecx = 0x3e8` 参数线索；
- XOR 候选中出现带有 `SECMIND-REVERSE-OK` 的编码字符串片段；
- 报告没有建立 DLL 注入、进程镂空或 APC 注入的完整 API 链。

### 题目结论

该样本的核心逻辑是：读取一个命令行口令，使用 XOR `0x5A` 处理内置数据，口令匹配后在当前目录写入本地结果文件。测试域名是样本中的文本内容，不代表真实网络访问。

静态分析支持“本地文件处理和简单字符串混淆”结论；不能仅凭导入表中的 `Sleep` 或 `VirtualProtect` 断言样本主逻辑一定执行了延时或内存保护修改，因为这些 API 也可能来自编译器运行库或启动代码。

## 3. 验证用例一：进程镂空链

### 测试输入来源

来源文件：`tests/test_reverse_triage_v087.py`，测试函数：`test_process_hollowing_chain_is_evidence_bound_and_read_only`。测试通过 `b"..."` 字节串在临时目录中构造一个名为 `subject.c` 的源码输入，然后交给 `ScenarioExecutor`，不会从外部样本目录读取文件。

源码测试输入依次包含：

```text
CreateProcessA(..., CREATE_SUSPENDED, ...)
NtUnmapViewOfSection
VirtualAllocEx
WriteProcessMemory
SetThreadContext
ResumeThread
```

### 模型实现的功能

- 将 API 调用按规则分组；
- 要求同一分析对象中出现完整链条，而不是只命中单个 API；
- 为每个命中 API 建立源偏移、行号、SHA256 和证据 ID；
- 将结果映射到 MITRE ATT&CK `T1055.012`。

### 验证结论

识别结果为：

```text
行为：process_hollowing
置信度：high
MITRE：T1055.012 - Process Injection: Process Hollowing
```

结论是“静态代码中存在完整的进程镂空能力链”，不是“样本运行时已经完成进程镂空”。

## 4. 验证用例二：远程 DLL 注入链

### 测试输入来源

来源文件：`tests/test_reverse_triage_v087.py`，测试函数：`test_dll_injection_requires_the_complete_remote_chain`。该测试同时构造完整链和不完整链，验证完整性门槛。

完整测试输入包含：

```text
OpenProcess
VirtualAllocEx
WriteProcessMemory
CreateRemoteThread
LoadLibraryA/LoadLibraryW
```

同时测试了只有 `VirtualAllocEx` 和 `WriteProcessMemory` 的不完整输入。

### 模型实现的功能

- 要求完整的远程分配、写入、远程线程和 DLL 加载链；
- 要求链条位于同一静态函数范围内；
- 缺少 `OpenProcess`、远程线程或 `LoadLibrary` 时不判定为 DLL 注入；
- 将完整链条映射到 `T1055.001`。

### 验证结论

完整输入识别为：

```text
行为：dll_injection
置信度：high
MITRE：T1055.001 - Process Injection: Dynamic-link Library Injection
```

不完整输入的结论为空行为，系统保留“证据不足”说明，没有因为命中两个 API 而误报 DLL 注入。

## 5. 验证用例三：APC 注入、RC4 载荷和反调试组合

### 测试输入来源

来源文件：`tests/test_reverse_triage_v087.py`，测试函数：`test_apc_rc4_native_and_debug_chain_is_evidence_bound`。测试输入是临时构造的源码字节串，不是独立二进制样本。

输入同时包含：

- `NtOpenProcess`、`NtAllocateVirtualMemory`、`NtWriteVirtualMemory`、`NtQueueApcThread`、`NtAlertResumeThread`；
- `rc4_init`、`rc4_crypt`、`encrypted_shellcode`、`rc4_key`；
- `GetModuleHandleA`、`GetProcAddress`、`ntdll.dll`；
- `NtQueryInformationProcess`、`debugPort`、`0xFFFFFFFF`。

### 模型实现的功能

- 识别 APC 注入完整链并映射到 `T1055.004`；
- 识别 RC4 加密载荷特征并映射到 `T1027`；
- 识别动态 Native API 解析并映射到 `T1106`；
- 识别调试端口检查并映射到 `T1622`；
- 将行为、注入和规避分析分别放入答案结构，并共享证据绑定。

### 验证结论

该题识别出：

```text
apc_injection
encrypted_payload_decryption
dynamic_native_api_resolution
ntqueryinformationprocess_debug
```

对应 MITRE 集合包括 `T1055.004`、`T1027`、`T1106` 和 `T1622`。结论表示源代码静态特征完整，不表示 RC4 解密或 APC 调度已经在运行时发生。

## 6. 验证用例四：无正向信号输入

### 测试输入来源

来源文件：`tests/test_reverse_triage_v087.py`，测试函数：`test_empty_reverse_signature_result_does_not_negative_prime_primary`。测试输入同样是在临时目录中构造的普通源码字节串。

输入为普通的无行为源码，例如：

```c
int main(void) { return 0; }
```

### 模型实现的功能

- 扫描所有受支持的源码输入；
- 不匹配任何完整逆向规则时不生成正向行为；
- 不把“未发现行为”转换成恶意结论；
- 在主模型没有正向静态信号时保持空的前置场景上下文。

### 验证结论

结论为：

```text
没有发现可证据化的完整高置信度注入或规避行为链。
```

这不是“样本绝对安全”的证明，只表示在当前规则、输入范围和静态预算内没有发现正向证据。

## 7. 当前接入的工具和组件

| 工具/组件 | 接入方式 | 主要用途 |
| --- | --- | --- |
| `pe_reverse_analysis` | `ReversePeAnalysisTool` 实现 `BaseTool`，在 `default_registry()` 注册，并从 `secmind.tools` 导出 | Agent 运行时的 Windows PE 静态逆向分析 |
| Capstone | `pyproject.toml` 依赖，在 `reverse_pe_analysis.py` 中按 x86/x64 架构初始化 | 反汇编指令、调用、跳转和基本块 |
| `ToolBroker` | `ScenarioExecutor._invoke_reverse_pe_tool()` 通过 broker 执行工具 | 统一执行、超时、幂等、权限、租约和调用记录 |
| `Guardrail` / Tool Manifest | 工具声明 `workspace:read`、无网络、R1 风险、60 秒超时 | 限制工具只能读取当前任务工作区，不允许运行样本 |
| `ContentAddressedArtifactStore` | 输入样本先写入 CAS，工具证据携带样本 SHA256 | 保证分析对象不可变并支持证据校验 |
| `verify_scenario_evidence` / Claim | 工具证据和规则证据进入场景证据完整性门禁 | 防止无来源、哈希不一致或定位缺失的结论进入答案 |
| `reverse_triage.py` | `ScenarioExecutor.execute_reverse_triage()` 对文本源码走确定性规则引擎 | 识别完整注入、RC4、Native API 和反调试链 |
| `analyze_pe_sample.py` | 独立脚本调用 `build_report()` 并生成 JSON/Markdown | 离线评测和报告生成，不等同于 Agent 已调用工具 |

## 8. Agent 运行时接入链路

```text
TaskRequest
  -> primary_domain=forensics_static_reverse
  -> scoring_mode=reverse_behavior
  -> Scenario.REVERSE_TRIAGE
  -> ScenarioExecutor.execute_reverse_triage()
  -> 选择 .exe/.dll/.sys/.bin PE 附件
  -> ToolBroker.execute("pe_reverse_analysis", ...)
  -> ReversePeAnalysisTool.invoke()
  -> build_report()
  -> CAS/证据校验/Claim 校验
  -> ReverseBehaviorAnswer
```

源码文本输入则由同一个逆向场景先经过 `analyze_reverse_sources()`，用固定规则匹配完整链条，再经过相同的证据和 Claim 门禁。

独立运行 `analyze_pe_sample.py` 只能证明静态分析器本身可以工作。要证明 Agent 真正调用了工具，还必须同时检查：

- 运行报告中的 `reverse_pe_tool.status=success`；
- `tool_invocations` 中存在 `tool_name=pe_reverse_analysis` 且状态为 completed 的记录；
- 行为行包含证据 ID 和源定位；
- 输入样本 SHA256 与 CAS/证据记录一致。

## 9. 总体结论

当前系统已经能够针对逆向题目给出结构化、可审计的静态结论：

- 对 PE 样本：能够从结构、导入 API、反汇编、调用图和字符串线索形成能力判断；
- 对源码题目：能够识别完整进程注入、载荷解密、动态 Native API 和反调试规则链；
- 对不完整证据：不会仅凭单个 API 直接判定高危行为；
- 对无信号输入：保持证据不足，而不是反向推断为安全；
- 所有结论都绑定样本哈希、源码位置或指令位置，并声明静态证据不等于运行时事实。

当前仍未接入动态执行、沙箱 API 追踪、自动脱壳和完整反编译。因此，报告中的“结论”应理解为“静态证据支持的能力判断”。

## 10. 验证记录

本报告生成前已完成：

```text
pytest tests/test_tools.py tests/test_reverse_triage_v087.py -q
28 passed

pytest -q -m "not integration"
全部通过

Python compileall、Ruff、git diff --check
全部通过
```

PostgreSQL 集成测试仍依赖外部环境变量 `SECMIND_TEST_DATABASE_URL` 和 `SECMIND_TEST_CHECKPOINT_URL`，未配置时产生的失败与逆向实现无关。
