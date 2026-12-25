# Codex iTerm Skills

[English](README.md) · [MIT](LICENSE)

在同一个 iTerm2 窗口里，你可以请另一个 Codex 标签页回答问题，也可以把当前任务交给新对话。两个技能都使用中文指令，交接文档默认用简体中文。

## 试一试

在 Codex 中输入下面的提示。建议先列出标签页，确认目标对话的编号。

| 输入 | 结果 |
| --- | --- |
| `$iterm-peer 列出当前窗口的 Codex 标签页。` | 只读列出编号和标题。 |
| `$iterm-peer 问第 2 个标签页，哪些测试通过了？把答复带回来。` | 核对目标，用唯一标记匹配对方的新回复。 |
| `$iterm-handoff 为结算问题只写交接文档。` | 把当前进度、验证结果和下一步写入 Markdown 文件。 |
| `$iterm-handoff 把结算问题交接给新标签页。` | 在同一窗口打开新标签页，核对新对话的摘要和回执。新对话随后等待你的指令。 |

## 运行条件

- macOS 和 iTerm2。允许 AppleScript 控制 iTerm2，权限可在「系统设置 → 隐私与安全性 → 自动化」中查看。
- 终端能找到 `python3`、`zsh` 和 `codex`，且 `/usr/bin/python3` 可用。脚本仅使用 Python 标准库。交接启动脚本的完整路径只支持英文字母、数字、斜杠、点、下划线和连字符。
- Codex TUI 环境提供 `functions.exec`、`exec_command` 和 `codex_tui` 的线程列表、读取、发消息、等待及改名工具。只读消息的本地备用投递需要 `codex queue`。
- Codex 提供 `CODEX_THREAD_ID`，并在 `CODEX_HOME`（默认 `~/.codex`）下维护 `session_index.jsonl`。iTerm2 会话名应以 `(codex)` 结尾，终端标题需包含完整对话名。遇到重名可用 `/rename` 区分。

## 安装

```sh
git clone https://github.com/yezi56/codex-iterm-skills.git
cd codex-iterm-skills
./install.sh
```

安装后在 iTerm2 中启动新 Codex 对话。交接时会用到标签页定位功能，所以脚本会把两个技能一起复制到 `~/.agents/skills/`。遇到相同副本会跳过，遇到冲突会停止。升级时先将两个已安装目录移到技能目录外备份，更新仓库后再次运行安装脚本。

## 隐私与回执

[跨标签页通信](iterm-peer/SKILL.md)会读取 iTerm2 会话标题以定位当前窗口，必要时读取本机 Codex 会话记录核实回复。队列标记保存在 `~/.cache/iterm-peer/`。目标对话忙碌时，已入队的消息可能仍在等待处理，重试前请先核对回执。

[任务交接](iterm-handoff/SKILL.md)将文件保存在 `~/Documents/handoffs/<主题>/`，文件权限仅允许所有者读写。请留意文稿目录的云同步设置，避免在消息和交接文档中写入凭据或私人数据。阅读回执只确认新对话已回复，继续执行任务需要另行下达指令。
