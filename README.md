# Codex iTerm Skills

[简体中文](README.zh-CN.md) · [MIT](LICENSE)

Ask another Codex tab a question or hand a long task to a fresh session in the same iTerm2 window. Both skills use Chinese instructions. Handoff notes default to Simplified Chinese.

## Try it

Run these prompts inside Codex. Start with the first one to check which tabs Codex can identify.

| Prompt | What happens |
| --- | --- |
| `$iterm-peer List the Codex tabs in this window.` | Lists tab numbers and titles without sending a message. |
| `$iterm-peer Ask tab 2 which tests passed and bring back the answer.` | Checks the target and looks for a new reply carrying a unique marker. |
| `$iterm-handoff Save a handoff for the checkout bug. Keep this tab open and only write the file.` | Saves a Markdown note with the current state, evidence and next steps. |
| `$iterm-handoff Hand the checkout bug over to a new tab.` | Opens a sibling tab and looks for the new session’s summary and receipt. The new session waits for your instructions. |

## Requirements

- macOS with iTerm2 and permission to control it through AppleScript. Check **System Settings → Privacy & Security → Automation** if macOS blocks access.
- Python 3 on PATH and at `/usr/bin/python3`, zsh and the `codex` executable on PATH. The scripts use the Python standard library. The handoff launcher expects a script path with ASCII letters, digits, slashes, dots, underscores or hyphens.
- A Codex TUI environment exposing `functions.exec`, `exec_command` and the `codex_tui` tools for listing, reading, messaging, waiting and renaming threads. The optional local fallback for read-only messages needs `codex queue`.
- Codex must supply `CODEX_THREAD_ID` and maintain `session_index.jsonl` under `CODEX_HOME` (default `~/.codex`). iTerm2 session names must end in `(codex)` and terminal titles must include the full thread name. Use `/rename` to distinguish duplicate names.

## Install

```sh
git clone https://github.com/yezi56/codex-iterm-skills.git
cd codex-iterm-skills
./install.sh
```

Start a new Codex session in iTerm2. The installer copies both skills to `~/.agents/skills/` because handoff uses peer for tab discovery. It skips identical copies and stops on conflicts. To upgrade, back up and move the two installed folders outside the skills directory, update your checkout and run the installer again.

## Privacy and verification

[Peer](iterm-peer/SKILL.md) reads iTerm2 session titles to locate the current window and can inspect local Codex session logs to verify a reply. It stores queue markers in `~/.cache/iterm-peer/`. A queued message can still be waiting for a busy tab. Check the receipt before retrying.

[Handoff](iterm-handoff/SKILL.md) saves notes under `~/Documents/handoffs/<topic>/` with owner-only file permissions. Check whether Documents syncs to cloud storage. Keep credentials and private data out of prompts and notes. The receipt confirms a response from the receiving session. Work described in the note requires a separate instruction.
