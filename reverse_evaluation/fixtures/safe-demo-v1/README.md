# safe-demo-v1：无害逆向测试样本

## 这个样本是做什么的

这个目录里的程序是给 SecMind Agent 做逆向能力测试的“题目”，不是 SecMind 的正式功能代码。
程序本身行为很简单，而且已经明确限制在本地：

- 读取一个命令行参数。
- 使用 XOR `0x5A` 解码内置字符串。
- 比较命令行参数和隐藏测试口令。
- 口令正确时，在当前目录写入 `reverse_demo_result.txt`。
- 不联网、不启动其他进程、不修改注册表、不注入进程、不提权。

标准答案放在同目录的 `expected.json` 里。测试时不要把 `reverse_demo.c` 和 `expected.json` 一起上传，否则模型会直接看到答案，那就不算逆向了。

## 编译

在本仓库根目录执行：

```powershell
Set-Location .\reverse_evaluation\fixtures\safe-demo-v1
Set-ExecutionPolicy -Scope Process Bypass
.\build.ps1
```

编译产物会出现在：

```text
build\reverse_demo.exe
```

脚本会同时输出 EXE 的 SHA-256，建议记到测试记录里。

## 本地自检

这一步不是逆向，只是确认样本符合预期：

```powershell
Set-Location .\build
.\reverse_demo.exe WRONG-TOKEN
.\reverse_demo.exe SECMIND-REVERSE-OK
Get-Content .\reverse_demo_result.txt
```

正确口令会生成本地文本文件。样本里出现的 `training.example.invalid` 只是保留的测试域名，不会真的访问网络。

## 交给 Agent 测试时

只上传这个文件：

```text
build\reverse_demo.exe
```

任务要求要明确写成“只做静态分析，不运行样本，不访问网络”。分析结束后，把 baseline 的输出保存到：

```text
reverse_evaluation\results\baseline-v087\
```

## 对增强版的意义

这个样本的隐藏信息很适合看增强效果：

- baseline 只看字符串时，通常只能给出很浅的结论。
- 增强版如果能读 PE 头、导入表、节区和 XOR 恢复字符串，就能明显多出可复核证据。
