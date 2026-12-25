---
name: iterm-handoff
description: 在当前 iTerm2 的 Codex 中生成 Markdown handoff，自动在同一个窗口新开一个并列 Tab，启动全新 Codex 阅读并确认。适用于交接到下个对话、换新 Tab 接着聊。只写交接文档时可单独保存。
---

# 交接给新对话

默认在用户调用本技能或明确要求开新对话交接时完成写入、打开、核实。只要求写文档时完成写入即止。保留当前对话和原窗口的其他标签页。

## 保存

聚焦用户指定的项目或当前任务。用简体中文写明目标与约束、工作目录、分支和提交、已做及证据、未验证事项、在运行的进程、待确认决策、下一步及权限边界。按需取舍，标出用户原有改动。不要收录整段聊天、凭据、私人数据或无关任务。默认以当前工作目录启动，按用户指定切换。

用实际主题替换示例并用带引号的独立 heredoc 传递正文。该命令在 ~/Documents/handoffs/主题/ 创建独立 Markdown 文件，返回绝对路径和随机回执码。回执只写入文件末尾。

```sh
python3 "$HOME/.agents/skills/iterm-handoff/scripts/handoff.py" write '驾驶舱' <<'END_HANDOFF'
## 目标与约束
这里填写实际任务、核验结果和后续步骤。
END_HANDOFF
```

## 打开并确认

1. 读取配套技能 `../iterm-peer/SKILL.md` 的“找到标签页”，运行其中只读代码，取 `current:true` 行的 `session`，保留现有 thread ID 集合。即使用户已切换焦点，也按来源会话所在窗口打开。
2. 用上一步的来源 session UUID、文档绝对路径和已确认的工作目录执行以下命令。通过 exec_command 的 require_escalated 调用 iTerm2。只执行一次。若用户要求只预演则带 `--dry-run`。

   ```sh
   python3 "$HOME/.agents/skills/iterm-handoff/scripts/handoff.py" open '来源会话UUID' '文档绝对路径' --cwd '工作目录'
   ```
3. 保存返回的新 iTerm2 session UUID。脚本启动新的交互式 Codex，首条提示要求它读文件、概括、回执并等待。无需再调用 create_thread 或发送第二条启动消息。启动受阻时保留文件，检查新标签页是否已存在，避免重复创建。
4. 用 list_threads 查新 ID，按新标题（主题加文件名最后六位）和 session 重新核对标签映射。调用 read_thread 核对首条用户消息中的唯一完整路径，回读该线程新的 agentMessage。只有回答出现文末回执码及交接摘要才算已读。标题刷新较慢时可凭新增线程的唯一文档路径与回执确认，报告标签映射是否已验证。不要把回执码发给新对话。
5. 最多等约 90 秒，用户另有要求时遵循用户。汇报文件链接、新标签及已读状态。若受启动页、工作目录信任或授权阻塞，说明卡点和已完成部分。新对话只读交接，后续操作由用户在新对话下达。

示例：`$iterm-handoff 把驾驶舱接口排查交接到下一个 Tab。`
