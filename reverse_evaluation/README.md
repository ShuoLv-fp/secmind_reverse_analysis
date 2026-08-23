# 逆向评测目录

这个目录是独立的逆向工程评测区，和仓库原有的 `evaluation/` 分开。
目标很简单：先证明 baseline 能跑，再把分析能力一层层补强，最后对比增强前后的差异。

## 目录结构

- `fixtures/safe-demo-v1/`：自制的安全样本、源码、构建脚本和标准答案。
- `results/baseline-v087/`：未增强 baseline 跑出来的结果。
- `results/enhanced/`：加入静态逆向增强后跑出来的结果。
- `tools/analyze_pe_sample.py`：增强版静态分析脚本。
- `run_enhanced.ps1`：一键生成增强结果的 PowerShell 入口。

## 这次优化了什么

baseline 的问题是视角太窄，基本只能看字符串，所以会出现“能跑，但结论很浅”的情况。
增强版补了这些能力：

- PE 结构解析：识别架构、入口点、节区、镜像基址、DLL 特征位。
- 导入表分析：直接列出真实 API，不再只看原始字节。
- 行为线索归纳：根据导入函数判断文件、字符串、内存相关行为。
- XOR 启发式恢复：尝试从数据区找回隐藏字符串和域名线索。

## 这次真正改进了主 agent 的哪里

为了让整个 agent 在正式测试时也能做这类分析，我把能力接进了运行时工具层：

- `src/secmind/reverse_pe_analysis.py`：公共静态分析逻辑，负责读取 PE 头、节区、导入表和启发式字符串。
- `src/secmind/tooling/builtin_reverse_pe.py`：正式 tool 封装，agent 可以像调用其他工具一样调用它。
- `src/secmind/tooling/factory.py`：把新工具注册进默认 registry。
- `src/secmind/tools.py`：把新工具导出到公共 facade。
- `pyproject.toml`：补上 `lief` 依赖，保证这个功能在新环境里也能安装。
- `tests/test_tools.py`：补了工具和 registry 的测试，确认它确实进入主链路。

## 还没做完的部分

- 反汇编级函数识别还没有接上。
- 动态分析和沙箱验证还没有接上。

这意味着增强版已经比 baseline 更像“真正的静态逆向”，但还不是最终形态。

## 怎么运行增强版

先确保样本已经编译完成：

```powershell
Set-Location F:\大模型\26挑战杯网安智能体\secmind\reverse_evaluation\fixtures\safe-demo-v1
.\build.ps1
```

再生成增强结果：

```powershell
Set-Location F:\大模型\26挑战杯网安智能体\secmind
.\reverse_evaluation\run_enhanced.ps1
```

输出会写到：

```text
reverse_evaluation\results\enhanced\
```

## 如何理解结果

- `report.md`：给人看的中文摘要。
- `report.json`：给程序和后续对比用的结构化结果。
- 如果你要和 baseline 对照，就比较 `results/baseline-v087/` 和 `results/enhanced/`。

## Agent 如何调用 PE 逆向工具

下面记录完整 Agent 运行时的真实调用链。`reverse_evaluation/tools/analyze_pe_sample.py` 可以单独生成增强报告，但它不是 Agent 调用证明；Agent 是否真正调用工具，必须同时检查运行报告和 `tool_invocations` 数据表。

### 1. 启动 API 和 Worker

API 负责接收上传和创建任务，Worker 负责取任务并执行工具。两个进程必须使用同一个 `SECMIND_DATABASE_URL`。推荐 API 使用 `api` 角色，独立 Worker 使用 `worker` 角色，避免 `embedded` API 与独立 Worker 重复处理同一任务。

```powershell
Set-Location "F:\大模型\26挑战杯网安智能体\secmind"
$env:SECMIND_RUNTIME_ROLE = "api"
$env:SECMIND_API_PORT = "8080"
.\.venv\Scripts\secmind-api.exe
```

```powershell
Set-Location "F:\大模型\26挑战杯网安智能体\secmind"
$env:SECMIND_RUNTIME_ROLE = "worker"
.\.venv\Scripts\secmind-worker.exe
```

检查 API：

```powershell
Invoke-RestMethod "http://127.0.0.1:8080/health/live"
```

### 2. 上传 PE 样本

样本不会被启动。API 只保存文件并返回不可变上传引用 `ref`。

```powershell
$base = "http://127.0.0.1:8080"
$exe = (Resolve-Path ".\reverse_evaluation\fixtures\safe-demo-v1\build\reverse_demo.exe").Path
$upload = (curl.exe -sS -X POST "$base/api/v1/uploads" -F "file=@$exe") | ConvertFrom-Json
$upload.ref
```

### 3. 创建逆向任务

触发 PE 工具的关键字段是：

```json
{
  "primary_domain": "forensics_static_reverse",
  "scoring_mode": "reverse_behavior",
  "attachments": [
    {"ref": "上传接口返回的 ref", "name": "reverse_demo.exe"}
  ]
}
```

每次测试都必须使用新的 `client_request_id`。不要随意添加不匹配的 `evaluation_metadata`、`task_metadata` 和 `evaluation_contract_digest`，否则任务会在 API 校验阶段被拒绝。

### 4. 场景路由和工具触发

任务进入 Worker 后的调用链是：

```text
TaskRequest
  -> scoring_mode=reverse_behavior
  -> Scenario.REVERSE_TRIAGE
  -> ScenarioExecutor.execute_reverse_triage()
  -> 检查附件后缀 .exe/.dll/.sys/.bin
  -> 选择 PE 文件
  -> ToolBroker.execute("pe_reverse_analysis", ...)
  -> ReversePeAnalysisTool.invoke()
  -> reverse_pe_analysis.build_report()
```

因此，只有逆向评分模式并且附件是 PE 类文件时，才会进入这条工具调用路径。普通代码审计任务不会自动调用该工具。

### 5. ToolBroker 的安全边界

`ToolBroker` 在执行 `ReversePeAnalysisTool` 前会完成：

- 检查 `pe_reverse_analysis` 是否已注册。
- 校验参数中存在 `target`。
- 检查目标是否位于当前任务的不可变工作区。
- 只授予 `workspace:read` 权限，不运行样本，不访问网络。
- 校验调用幂等性、Worker 租约和 fence。
- 将工具调用的开始、成功或失败写入 `tool_invocations`。

此前失败的原因是调用上下文错误地使用了固定的 `lease_fence=0`。现在调用会继承当前任务的真实租约：

```python
lease_fence = state.lease.fence
lease_owner_id = state.lease.owner_id
```

### 6. PE 分析器实际完成的工作

`src/secmind/reverse_pe_analysis.py` 目前支持：

- DOS/NT/Optional Header 解析。
- x86、x64、ARM 等机器架构识别。
- ImageBase、入口点、子系统、对齐方式和镜像大小解析。
- 节区名称、虚拟大小、文件大小、偏移、熵值和权限特征解析。
- 导入 DLL、导入函数、IAT 地址和函数数量解析。
- `DYNAMIC_BASE`、`NX_COMPAT` 等 DLL 安全特征识别。
- ASCII 字符串提取。
- 非执行节区的简单 XOR 字符串候选扫描。
- 基于导入 API 的行为提示，例如文件读写、内存保护、异常处理和延时。

当前尚未包含完整反汇编、函数识别、控制流图、动态执行、调试器跟踪和沙箱行为验证。XOR 扫描属于启发式方法，结果可能包含误报。

### 7. 如何证明工具调用成功

任务结束后检查 API 报告：

```powershell
$report = Invoke-RestMethod "$base/api/v1/runs/$runId/report"
$report.coverage.reverse_pe_tool | ConvertTo-Json -Depth 20
```

成功时应看到：

```json
{
  "tool_name": "pe_reverse_analysis",
  "status": "success",
  "architecture": "x86-64",
  "section_count": 10,
  "import_library_count": 2,
  "evidence_count": 1
}
```

还可以查询数据库：

```powershell
@'
from sqlalchemy import create_engine, text
import os

engine = create_engine("sqlite:///./data/secmind.db")
with engine.connect() as conn:
    rows = conn.execute(
        text("""
            SELECT invocation_id, tool_name, status, owner_id, fence, error
            FROM tool_invocations
            WHERE run_id = :run_id
            ORDER BY created_at
        """),
        {"run_id": os.environ["RUN_ID"]},
    ).mappings().all()
    for row in rows:
        print(dict(row))
'@ | .\.venv\Scripts\python.exe -
```

数据库中应存在 `tool_name=pe_reverse_analysis` 且 `status=completed` 的记录。只有报告摘要和数据库记录同时存在，才能证明完整 Agent 工具调用成功；单独运行 `analyze_pe_sample.py` 只能证明分析器本身可以工作。

### 8. 独立增强报告和 Agent 报告的区别

`results/enhanced/report.json` 是独立增强脚本生成的详细报告，包含完整节区和导入列表。Agent API 报告默认公开摘要、证据和覆盖率，不会自动把整个工具原始 payload 写入 `reverse_evaluation/results/`。

如需保存 API 返回结果：

```powershell
$report | ConvertTo-Json -Depth 100 | Set-Content ".\reverse_evaluation\results\agent-live-report.json" -Encoding utf8
```
