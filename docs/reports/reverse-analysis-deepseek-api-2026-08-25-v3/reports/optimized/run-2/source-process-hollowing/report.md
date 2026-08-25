# 逆向分析业务报告：source-process-hollowing

> **运行状态：已完成 (completed)**

## 任务身份与回执

- 题集：`secmind-reverse-safe-12-v1`
- 版本：`optimized`；独立重复：`2`
- 样本 SHA256：`5c4309387a4a420cb1e962c429481121faca936f79932cb335caa0ddfee9bf56`
- 模型：`deepseek` / `deepseek-v4-flash`
- 模型回执：`receipt.json`

## 管理摘要

检测到进程镂空（Process Hollowing）技战术行为，相关证据已由静态封存证据包提供，确认攻击者可能通过镂空合法进程以规避检测并执行恶意代码。

## 逆向分析

根据封存证据包，识别到完整进程镂空链，涉及创建挂起进程、卸载原映像、写入恶意负载并恢复线程等步骤。证据显示使用Process Hollowing（T1055.012）技术，属于进程注入类攻击。

## 证据边界

静态/模拟证据边界：除非封存证据明确标记 observed_runtime，本报告不得将事实视为宿主原生运行时观测。

- 导入语义：`unspecified`
- 证据来源：static

## 发现与风险

### 进程镂空技战术行为（高 / 置信度：高）
- 业务影响：攻击者可利用该技术逃避安全软件检测，在受感染主机上执行任意代码，可能导致数据泄露、系统控制权丧失等严重后果。
- 技术说明：静态证据确认存在进程镂空行为，攻击者通过创建挂起进程、卸载合法映像并注入恶意负载，最终恢复线程执行，实现代码执行与规避检测。
- 证据：evidence-c4d7e66f33647bb267aaafa473ca322247fab8a58646acb453a8e44fefe5b691, evidence-6251b80e80e115c8deb2baf3c5d04e22a9288add980bf60235171a82ff71ae87, evidence-e87c17ba429fdd21b61f8ce2cb0789d21b011afbb051b43a6fe63b2118cdc82f

- 总体风险：高
- 影响范围：受感染主机及其网络可达资源
- 可利用性：中
- 紧迫度：高

## 给决策者的建议

### [P0] 立即隔离受影响主机并展开取证调查
- 决策角色：安全负责人
- 理由：进程镂空可导致恶意代码在合法进程上下文中执行，规避检测并扩大影响。
- 预期结果：限制攻击横向移动，收集证据以溯源和清除威胁。

## 后续步骤

- 确认受影响主机清单并隔离
- 分析恶意负载来源及功能
- 检查相关日志以还原攻击链

## 局限与未知项

### 局限
- 静态分析为主，未包含运行时行为验证

### 未知项
- 恶意负载具体功能及C2通信细节

## 证据引用

- evidence-c4d7e66f33647bb267aaafa473ca322247fab8a58646acb453a8e44fefe5b691
- evidence-6251b80e80e115c8deb2baf3c5d04e22a9288add980bf60235171a82ff71ae87
- evidence-e87c17ba429fdd21b61f8ce2cb0789d21b011afbb051b43a6fe63b2118cdc82f
- evidence-69de2330976eb31cd7eebe47d0aea94a235b09b93cda76d74af8571c22d77f04
- evidence-934c4d26471637b6a97510e2ea4ac498d9b22a0ed1efddfa94b2993e057df82c
- evidence-820fafe99d94ca01fa929e68515840c2da5cff4327455e33c85e2327ea6eed4a
- evidence-1b81a42ed8d17fb2059de674a86068f23b70e3eb50a03c27fa0fe8f98f52a0fc
