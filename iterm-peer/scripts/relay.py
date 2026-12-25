"""Local delivery and receipt checks when the TUI transport fails."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import uuid

import tabs


def history(thread):
    home = Path(os.environ.get("CODEX_HOME") or Path.home()/".codex")
    files = list((home/"sessions").glob(f"*/*/*/rollout-*-{thread}.jsonl"))
    if len(files) != 1:
        raise ValueError("无法唯一定位目标本机记录，停止自动补发")
    with files[0].open("rb") as stream:
        meta = json.loads(stream.readline())
        if meta.get("type") != "session_meta" or meta["payload"]["id"] != thread:
            raise ValueError("会话标识不一致")
    return files[0]


def check(path, marker):
    state = {"state": "unconfirmed"}
    with path.open("rb") as stream:
        for line in stream:
            if marker.encode() not in line:
                continue
            item = json.loads(line)
            if item.get("type") != "response_item":
                continue
            p = item["payload"]
            if p.get("type") == "function_call_output" and p.get("namespace") == "codex_tui" and p.get("name") == "send_message_to_thread" and marker in str(p.get("output")):
                state["state"] = "received"
            if p.get("type") != "message":
                continue
            body = "\n".join(i.get("text", "") for i in p.get("content", []))
            if marker not in body:
                continue
            if p.get("role") == "user":
                state["state"] = "received"
            if p.get("role") == "assistant" and p.get("phase") == "final_answer":
                return {"state": "replied", "id": p.get("id"), "reply": body[:1600]}
    return state


def enqueue(thread, session, marker, body, path):
    source = str(uuid.UUID(os.environ["CODEX_THREAD_ID"]))
    if source == thread:
        raise ValueError("不能发给自己")
    prompt = f"{marker} 来自 Codex 对话 {source}。同标记只处理一次。仅作只读问询，请在本对话最终答复中带上标记，来源会回读。\n{body}"
    if not body or len(prompt.encode()) > 1000:
        raise ValueError("请提供问题，含消息头不超过 1000 UTF-8 字节")
    for delay in (0, 2, 4):
        time.sleep(delay)
        result = check(path, marker)
        if result["state"] != "unconfirmed":
            return result
    if not any(r["thread"] == thread and r["session"] == session and not r["current"] for r in tabs.inventory()):
        raise ValueError("标签已变动或目标有重名，停止发送")
    folder = Path.home()/".cache"/"iterm-peer"
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    try:
        (folder/f"{thread}-{marker}").touch(mode=0o600, exist_ok=False)
    except FileExistsError:
        return {"state": "already_attempted"}
    result = check(path, marker)
    if result["state"] != "unconfirmed":
        return result
    proc = subprocess.run(["codex","queue","--thread",thread,"--message",prompt,"--resume"],
                          text=True, capture_output=True, timeout=30)
    return {"state": "queued" if proc.returncode == 0 else "queue_error",
            "exit": proc.returncode, "detail": (proc.stdout + proc.stderr).replace(prompt, "…")[:500]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["status", "queue"])
    parser.add_argument("thread", type=uuid.UUID)
    parser.add_argument("marker")
    parser.add_argument("--session", type=uuid.UUID)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]{12,64}", args.marker):
        parser.error("请使用 12 到 64 位字母数字及连字符组成的唯一标记")
    thread = str(args.thread)
    path = history(thread)
    if args.action == "queue":
        if not args.session:
            parser.error("需要 --session")
        result = enqueue(thread, str(args.session).upper(), args.marker, sys.stdin.read().strip(), path)
    else:
        result = check(path, args.marker)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except subprocess.TimeoutExpired:
        sys.exit("调用超时，交付状态待核实，请仅回查")
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
        sys.exit(str(exc))
