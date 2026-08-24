# SecMind 安全逆向评测

本目录提供 12 题固定、安全、可复现的逆向评测，以及 `predict → seal → score → render` 四阶段入口。题集只包含仓库自制 PE、合成源码和畸形文件，不下载或执行真实恶意软件。

## 题集与结果

- `cases/manifest.json`：12 题输入清单，不含答案。
- `gold/expected.json`：评分阶段才读取的金标。
- `fixtures/`：安全 PE、源码、CAPE fixture 和畸形 PE。
- `results/audit-2026-08-24/`：旧版 `dfff9aa`、当前版 `2044c3a`、优化版三组已封存离线结果。
- `tooling/speakeasy.lock.json`：Speakeasy commit 与归档 SHA256。
- `../docs/reports/reverse-analysis-audit-2026-08-24/`：HTML、JSON、CSV、Markdown、运行清单、原始报告和归一化报告。

## 能力边界

主项目当前有两条静态链：纯 Python 的 PE 头/节区/导入/字符串/XOR 启发式分析，以及源码完整 API 链规则。它没有主项目级 Capstone 反汇编、函数识别、CFG、调用图、反编译、参数或数据流实现。

动态增强是固定 profile 的 Speakeasy API 仿真，不是宿主原生 PE 执行，也不是 Windows VM。CAPE 只实现 JSON 归一化和受控 HTTP 契约；真实提交默认关闭，本机未部署 CAPE Windows 客体。

## 四阶段运行

以下示例运行优化版。预测阶段接口没有 `gold` 参数；评分前会核对预测文件 SHA256。

```bash
.venv/bin/python reverse_evaluation/evaluate.py predict \
  --manifest reverse_evaluation/cases/manifest.json \
  --output /tmp/secmind-predictions.json \
  --arm optimized \
  --implementation-root . \
  --suite-root .

.venv/bin/python reverse_evaluation/evaluate.py seal \
  --predictions /tmp/secmind-predictions.json \
  --output /tmp/secmind-predictions.seal.json

.venv/bin/python reverse_evaluation/evaluate.py score \
  --predictions /tmp/secmind-predictions.json \
  --seal /tmp/secmind-predictions.seal.json \
  --gold reverse_evaluation/gold/expected.json \
  --metrics /tmp/secmind-metrics.json \
  --cases /tmp/secmind-case-results.csv
```

重新生成展示报告：

```bash
.venv/bin/python reverse_evaluation/evaluate.py render \
  --results-root reverse_evaluation/results/audit-2026-08-24 \
  --output-dir docs/reports/reverse-analysis-audit-2026-08-24 \
  --gold reverse_evaluation/gold/expected.json \
  --live-status blocked_missing_deepseek_credential
```

导出两条固定 Speakeasy 路径的原始与归一化报告：

```bash
.venv/bin/python reverse_evaluation/tools/export_speakeasy_reports.py \
  --raw-output-dir docs/reports/reverse-analysis-audit-2026-08-24/raw-reports \
  --normalized-output-dir docs/reports/reverse-analysis-audit-2026-08-24/normalized-reports
```

## 结果解释

离线结果用于验证确定性代码和证据链，只证明本题集。`static_presence` 不能被写成运行时调用；Speakeasy 事件只能写成 `observed_runtime`（仿真）；动态失败必须保留静态事实并降级为 `partial/unavailable`。

DeepSeek 配对 Live 尚未执行：本机没有独立 `SECMIND_DEEPSEEK_API_KEY`，代码明确禁止借用 Qwen 凭据。配置独立密钥后再运行 Live，并把结果标记为探索性观察。

## DeepSeek 配对 Live

Live 入口只接受已经 seal 的当前版或优化版证据文件，调用前会再次验证 SHA256。它固定官方端点、`deepseek-v4-flash`、thinking enabled、reasoning effort high 和 JSON object 输出；保存可公开的请求/响应摘要、Token、延迟、重试次数和按运行时间估算的人民币费用，但不保存密钥或隐藏思维链。

先运行不读取金标、不发网络请求的双臂预检。缺少密钥时它仍会写出脱敏的 `live-preflight.json`，并以退出码 2 明确表示尚未就绪：

```bash
.venv/bin/python reverse_evaluation/live_preflight.py \
  --manifest reverse_evaluation/cases/manifest.json \
  --current-evidence reverse_evaluation/results/audit-2026-08-24/current/predictions.json \
  --current-seal reverse_evaluation/results/audit-2026-08-24/current/predictions.seal.json \
  --optimized-evidence reverse_evaluation/results/audit-2026-08-24/optimized/predictions.json \
  --optimized-seal reverse_evaluation/results/audit-2026-08-24/optimized/predictions.seal.json \
  --output docs/reports/reverse-analysis-audit-2026-08-24/live-preflight.json
```

预检 `ready=true` 后，分别执行两组。请在本地安全地设置独立密钥，不要把它写入命令历史或提交到仓库：

```bash
SECMIND_MODEL_MODE=live SECMIND_ALLOW_LIVE_MODELS=true \
  .venv/bin/python reverse_evaluation/live.py \
  --manifest reverse_evaluation/cases/manifest.json \
  --evidence reverse_evaluation/results/audit-2026-08-24/current/predictions.json \
  --seal reverse_evaluation/results/audit-2026-08-24/current/predictions.seal.json \
  --output reverse_evaluation/results/audit-2026-08-24/live-current.json

SECMIND_MODEL_MODE=live SECMIND_ALLOW_LIVE_MODELS=true \
  .venv/bin/python reverse_evaluation/live.py \
  --manifest reverse_evaluation/cases/manifest.json \
  --evidence reverse_evaluation/results/audit-2026-08-24/optimized/predictions.json \
  --seal reverse_evaluation/results/audit-2026-08-24/optimized/predictions.seal.json \
  --output reverse_evaluation/results/audit-2026-08-24/live-optimized.json
```

完成后分别对两个 Live 输出执行同样的 `seal` 和 `score`，形成以下严格命名的四件套：

- `live-{current,optimized}.json`
- `live-{current,optimized}.seal.json`
- `live-{current,optimized}.metrics.json`
- `live-{current,optimized}-case-results.csv`

随后用 `--live-root reverse_evaluation/results/audit-2026-08-24 --live-status completed_exploratory_pair` 重渲染。Renderer 会重新验证两组 seal 与 metrics SHA，并展示配对得分、Token 和费用；缺任一产物时拒绝把状态标为完成。费用快照来源为 [DeepSeek 官方定价](https://api-docs.deepseek.com/zh-cn/quick_start/pricing/)，实际账单以服务商回执为准。
