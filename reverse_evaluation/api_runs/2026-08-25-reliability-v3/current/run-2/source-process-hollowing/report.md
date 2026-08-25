# 逆向分析业务报告：source-process-hollowing

> **运行状态：已完成 (completed)**

## 任务身份与回执

- 题集：`secmind-reverse-safe-12-v1`
- 版本：`current`；独立重复：`2`
- 样本 SHA256：`5c4309387a4a420cb1e962c429481121faca936f79932cb335caa0ddfee9bf56`
- 模型：`deepseek` / `deepseek-v4-flash`
- 模型回执：`receipt.json`

## 管理摘要

完整进程镂空链已被识别，涉及创建挂起进程、写入恶意代码、修改入口点并恢复线程。静态证据支持该攻击链。

## 逆向分析

样本通过进程镂空技术（T1055.012）执行恶意代码。静态分析确认了以下链：1) 创建挂起进程；2) 分配并写入恶意载荷；3) 修改目标进程入口点；4) 恢复线程执行。证据包中的文件映射和导入表分析支持该结论。

## 证据边界

静态/模拟证据边界：除非封存证据明确标记 observed_runtime，本报告不得将事实视为宿主原生运行时观测。

- 导入语义：`unspecified`
- 证据来源：static

## 发现与风险

### 进程镂空攻击链（critical / 置信度：high）
- 业务影响：攻击者可在合法进程上下文中执行任意代码，绕过安全控制，可能导致数据泄露、系统控制或横向移动。
- 技术说明：样本使用进程镂空技术：创建挂起进程，写入恶意代码，修改入口点，恢复线程。静态证据显示相关API调用和内存操作。行为映射到MITRE ATT&CK T1055.012。
- 证据：evidence-c4d7e66f33647bb267aaafa473ca322247fab8a58646acb453a8e44fefe5b691, evidence-6251b80e80e115c8deb2baf3c5d04e22a9288add980bf60235171a82ff71ae87, evidence-e87c17ba429fdd21b61f8ce2cb0789d21b011afbb051b43a6fe63b2118cdc82f, evidence-69de2330976eb31cd7eebe47d0aea94a235b09b93cda76d74af8571c22d77f04, evidence-934c4d26471637b6a97510e2ea4ac498d9b22a0ed1efddfa94b2993e057df82c, evidence-820fafe99d94ca01fa929e68515840c2da5cff4327455e33c85e2327ea6eed4a, evidence-1b81a42ed8d17fb2059de674a86068f23b70e3eb50a03c27fa0fe8f98f52a0fc

- 总体风险：high
- 影响范围：system
- 可利用性：medium
- 紧迫度：high

## 给决策者的建议

### [P0] 立即隔离受影响系统并进行取证分析
- 决策角色：security_operations
- 理由：进程镂空表明存在活跃恶意活动，需防止进一步损害。
- 预期结果：遏制威胁并收集证据

### [P1] 评估并加强端点检测与响应规则
- 决策角色：security_engineering
- 理由：增强对进程创建和内存操作的监控，防止类似攻击。
- 预期结果：提高检测覆盖率

## 后续步骤

- 分析恶意代码行为
- 检查网络连接
- 更新威胁情报

## 局限与未知项

### 局限
- 仅静态分析

### 未知项
- 恶意代码具体功能
- 攻击者身份

## 证据引用

- evidence-c4d7e66f33647bb267aaafa473ca322247fab8a58646acb453a8e44fefe5b691
- evidence-6251b80e80e115c8deb2baf3c5d04e22a9288add980bf60235171a82ff71ae87
- evidence-e87c17ba429fdd21b61f8ce2cb0789d21b011afbb051b43a6fe63b2118cdc82f
- evidence-69de2330976eb31cd7eebe47d0aea94a235b09b93cda76d74af8571c22d77f04
- evidence-934c4d26471637b6a97510e2ea4ac498d9b22a0ed1efddfa94b2993e057df82c
- evidence-820fafe99d94ca01fa929e68515840c2da5cff4327455e33c85e2327ea6eed4a
- evidence-1b81a42ed8d17fb2059de674a86068f23b70e3eb50a03c27fa0fe8f98f52a0fc
