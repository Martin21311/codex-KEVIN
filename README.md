# Kevin Pet Plus

Windows x64 上的 [Kevin GPT Pet](https://github.com/1y149/Kevin/tree/main/GPT桌宠) 非官方增强包。让桌宠随 ChatGPT 启停，在支持的姿态下跟随鼠标，并用滚轮查看本机 Codex 会话统计。

## 用 Codex 安装

把下面这段话发给有本机操作权限的 Codex。

> 请从 https://github.com/Martin21311/codex-KEVIN 获取源码并检查安装脚本。按 README 在我的 Windows x64 电脑安装 Kevin Pet Plus，校验原版程序，保留已有配置，绑定当前本机 Codex 会话，找不到对应记录时跳过绑定。设置随 ChatGPT 启停并检查桌宠和统计面板。不要输出或上传会话正文、账号凭据或个人配置。

## 手动获取

[下载 Windows 增强包](https://github.com/Martin21311/codex-KEVIN/raw/refs/heads/main/Kevin-Pet-Plus-Windows.zip) · [校验值](./SHA256SUMS.txt)

## 安装与使用

- 默认安装在 %LOCALAPPDATA%\KevinPetPlus。联网从 https://github.com/1y149/Kevin/releases/tag/kevin-gpt-pet-v1.0.0 下载官方 Windows x64 包及 SHA256SUMS.txt，校验发布清单和内置摘要。原作的 LICENSE、NOTICE.md 和人物素材说明随原包保留。
- 已有原版压缩包和同版 SHA256SUMS.txt 时可传 -Cache 指定二者所在目录。使用 -NoStartup 可跳过登录启动。遇到已有 Kevin 请勿覆盖或同时运行两份。
- 启动助手等待 ChatGPT 或 Codex 桌面主窗口，最小化时继续运行。关闭窗口后约 3 至 6 秒退出桌宠。手动启动联动请用安装目录的 Start Kevin Plus.lnk。
- 支持待机眨眼、部分姿态的视线跟随、靠近和倾斜。悬停统计面板暂停轮播，滚轮翻页，移开后每 9 秒切页。Ctrl+Alt+H 隐藏或显示。
- 统计限绑定会话，包含额度快照、重置倒计时、今日和累计 Token、上下文估计及压缩次数。Git 变更数依赖本机 Git 和 -Project 目录。没有对应会话时不显示统计面板。没有用量事件时需要等一次本地 Codex 任务完成。
- 助手仅在本机处理指针相对方向、窗口状态与本地日志统计，安装后运行目录会产生个人数据，请只分享最初的增强包。更换绑定时退出助手和 Kevin，将程序/data/gpt.json 的 sessionId 改为本人本机线程 UUID，并将程序/data/project.json 的 path 设为对应工作目录。未绑定安装可重新部署到新目录。
- 卸载时右键退出 Kevin，删除 shell:startup 中的 Kevin Pet Plus.lnk，仅结束命令行指向该安装目录 kevin-link.py 或 kevin-stats.py 的 pythonw 进程，确认无需保存配置后删除该安装目录。不要结束其他 Python 程序。

