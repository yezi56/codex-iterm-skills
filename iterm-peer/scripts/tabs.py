"""Match live Codex thread IDs with iTerm2 tabs using full session names."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import uuid

INVENTORY = '''
if application "iTerm2" is not running then error "iTerm2 未启动"
tell application "iTerm2"
    set output to ""
    set delim to ASCII character 9
    repeat with w in windows
        set n to 0
        repeat with t in tabs of w
            set n to n + 1
            repeat with s in sessions of t
                tell s to set caption to variable named "session.terminalWindowName"
                if caption is missing value then set caption to ""
                if caption contains delim or caption contains linefeed or caption contains return then set caption to ""
                set runningCodex to (name of s ends with "(codex)")
                set output to output & (id of w as text) & delim & n & delim & (unique id of s) & delim & runningCodex & delim & caption & linefeed
            end repeat
        end repeat
    end repeat
    return output
end tell
'''


def names_for(live):
    names = {}
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    with (home / "session_index.jsonl").open() as index:
        for line in index:
            try:
                item = json.loads(line)
            except ValueError:
                continue
            if live is None or item.get("id") in live:
                names[item["id"]] = item.get("thread_name", "")
    return names


def resolve(raw, names, current):
    rows = []
    for line in raw.splitlines():
        if not line:
            continue
        window, tab, session, codex, caption = line.split("\t", 4)
        # Keep suffixes like "(3)" and match complete titles only.
        caption = re.sub(r"^[\u2800-\u28ff✓✔✗✘●◉⚠︎️ ]+", "", caption)
        caption = re.sub(r"^(?:\[.*?\] )?(?:Action Required|Working|Done|Error) \| ", "", caption)
        title, sep, _ = caption.rpartition(" | ")
        if not sep:
            title = caption
        matches = [key for key, name in names.items() if name and name == title] if codex == "true" else []
        rows.append(dict(window=int(window), tab=int(tab), session=session,
                         title=title if codex == "true" else None,
                         thread=matches[0] if len(matches) == 1 else None))
    me = [r for r in rows if r["thread"] == current]
    if len(me) != 1:
        raise ValueError("无法唯一定位本对话。请核实 iTerm2 标题和 Codex 对话名，重名可用 /rename 区分。")
    result = []
    for r in rows:
        if r["window"] != me[0]["window"]:
            continue
        if sum(x["thread"] == r["thread"] for x in rows) > 1:
            r = dict(r, thread=None)
        r["current"] = r["thread"] == current
        result.append(r)
    return result


def inventory(live=None):
    current = str(uuid.UUID(os.environ["CODEX_THREAD_ID"]))
    raw = subprocess.check_output(["/usr/bin/osascript", "-e", INVENTORY], text=True, timeout=12)
    return resolve(raw, names_for(None if live is None else live | {current}), current)


def main():
    live = None if sys.argv[1:] == ["--local"] else {str(uuid.UUID(t)) for t in sys.argv[1:]}
    rows = inventory(live)
    print(json.dumps(rows, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as e:
        sys.exit(str(e))
