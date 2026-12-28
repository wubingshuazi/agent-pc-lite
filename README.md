# Agent PC Lite

用一次采样回答两个问题。现在适合跑重任务吗？如果要启动一组后台作业，建议给它多少 CPU？

**[免费下载 v0.1.1](https://github.com/wubingshuazi/agent-pc-lite/releases/download/v0.1.1/agent-pc-lite-0.1.1.zip)**　·　[全部版本](https://github.com/wubingshuazi/agent-pc-lite/releases)　·　[反馈问题](https://github.com/wubingshuazi/agent-pc-lite/issues)　·　[AGPL-3.0-only](LICENSE)

原版由 [wubingshuazi](https://github.com/wubingshuazi/agent-pc-lite) 免费提供。使用这些功能无需向本项目购买激活码、订阅或专属账号。付费安装、培训和技术支持可以单独存在。核对版本时请以本仓库发布页的文件和校验值为准。

## 先试五种场景

Python 3.10 及以上。无需安装第三方库。在 Windows 下双击 `demo.cmd`，或在解压后的目录中执行以下命令。若只有 Python 启动器，可把 `python` 换成 `py -3`。

```console
python -B -m agent_pc_lite demo
python -B -m agent_pc_lite status --json
python -B -m agent_pc_lite status --game-exe example.exe
python -B -m agent_pc_lite probe
python -B -m unittest discover -s tests -v
```

`demo` 使用虚构数据。`status`、`probe` 需要 Windows。建议值按背景任务组占总 CPU 的百分比计算。实时查询只显示分类和建议。空任务组验证会在新建的空对象中依次写入并读取五档数值，随后关闭对象。

| 依次判断，首个匹配生效 | 建议上限 | 重任务 |
| --- | ---: | --- |
| 处于全屏或匹配指定进程 | 3% | 暂缓 |
| 可用内存不足 3 GiB 或提交比例达到 90% | 4% | 暂缓 |
| 未接电或电源状态不明 | 6% | 暂缓 |
| 接电且已空闲至少十分钟 | 10% | 可安排 |
| 其余情形 | 20% | 可安排 |

## 给自己的程序使用

```python
from agent_pc_lite import Conditions, advise

state = Conditions(on_ac=True, idle_seconds=60, available_bytes=8 << 30,
                   commit_percent=42, fullscreen=True)
plan = advise(state)
print(plan.cpu_percent, plan.defer_heavy)  # 3 True
```

默认没有游戏进程表。只有提供 `--game-exe` 时才枚举进程名做本地匹配。全屏视频或演示也可能被保护，窗口模式的游戏可显式指定。建议值取自一套个人电脑经验，不能保证帧率。程序不记录窗口标题、按键或截图，不启动后台任务，也不改变其他进程的限额。作为库使用时，由调用方决定是否采纳建议。

## 使用、修改和再分发

欢迎学习、改进和商业使用。项目采用 **GNU AGPL 第 3 版（仅此版本）**。请阅读 [完整许可证](LICENSE) 和 [来源、署名及第 7 条说明](NOTICE.md)。

- 重新分发应保留适用的版权和许可声明。交付修改版时标明修改及日期，并按同一许可提供受覆盖的作品。交付目标代码时按第 6 条提供对应源码。
- 如果修改后的程序支持用户通过网络远程交互，须按第 13 条向这些用户显著提供免费取得该版本对应源码的途径。
- 可提交问题和改进建议。请只附最小虚构样例，先去掉个人路径、聊天、密钥和真实工作资料。

Copyright (C) 2026 wubingshuazi. GNU AGPL version 3 only. See [NOTICE.md](NOTICE.md) for section 7 terms. No warranty.
