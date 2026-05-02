#!/usr/bin/env python3
"""
Droid PostToolUse hook — forwards tool call events to vibe-commentary.
Reads hook JSON from stdin, extracts key info, POSTs to commentary server.
"""
import json
import sys
import urllib.request
from typing import Optional, Dict


COMMENTARY_URL = "http://127.0.0.1:8765/events"
TIMEOUT = 1  # seconds, fail fast to never block Droid


def extract_file_path(tool_input: Dict) -> Optional[str]:
    """Extract file path from various tool input formats."""
    for key in ("file_path", "filePath", "directory_path", "path"):
        if key in tool_input:
            return tool_input[key]
    return None


def extract_command(tool_input: Dict) -> Optional[str]:
    """Extract shell command from Execute tool."""
    cmd = tool_input.get("command", "")
    if cmd:
        # Truncate long commands
        return cmd[:80] + "..." if len(cmd) > 80 else cmd
    return None


def extract_pattern(tool_input: Dict) -> Optional[str]:
    """Extract search pattern from Grep/Glob tools."""
    return tool_input.get("pattern", "")


def tool_to_event(tool_name: str, tool_input: Dict) -> Dict:
    """Convert Droid tool call into a vibe-commentary event."""
    file_path = extract_file_path(tool_input)

    # Map tool to readable event
    if tool_name == "Read":
        if file_path:
            content = "读取了 {}".format(file_path)
        else:
            content = "读取了一个文件"
    elif tool_name == "Create":
        if file_path:
            content = "创建了新文件 {}".format(file_path)
        else:
            content = "创建了一个新文件"
    elif tool_name == "Edit":
        if file_path:
            content = "编辑了 {}".format(file_path)
        else:
            content = "编辑了一个文件"
    elif tool_name == "Execute":
        cmd = extract_command(tool_input)
        content = "执行命令：{}".format(cmd) if cmd else "执行了一个命令"
    elif tool_name == "Grep":
        pattern = extract_pattern(tool_input)
        content = "搜索代码：{}".format(pattern) if pattern else "正在搜索代码"
    elif tool_name == "Glob":
        pattern = extract_pattern(tool_input)
        content = "寻找文件：{}".format(pattern) if pattern else "正在寻找文件"
    elif tool_name == "LS":
        content = "列出目录：{}".format(file_path) if file_path else "正在浏览目录"
    elif tool_name == "WebSearch":
        query = tool_input.get("query", "")[:60]
        content = "上网搜索：{}".format(query)
    elif tool_name == "FetchUrl":
        url = tool_input.get("url", "")[:60]
        content = "抓取网页：{}".format(url)
    elif tool_name == "Task":
        desc = tool_input.get("description", "")[:60]
        content = "启动子任务：{}".format(desc) if desc else "启动了一个子任务"
    elif tool_name == "TodoWrite":
        content = "更新了任务清单"
    else:
        content = "使用了 {} 工具".format(tool_name)

    return {"type": "tool_call", "content": content}


def main():
    try:
        input_data = json.load(sys.stdin)
    except json.JSONDecodeError:
        return  # ignore malformed input

    tool_name = input_data.get("tool_name", "")
    tool_input = input_data.get("tool_input", {})

    if not tool_name:
        return

    event = tool_to_event(tool_name, tool_input)

    try:
        data = json.dumps(event).encode("utf-8")
        req = urllib.request.Request(
            COMMENTARY_URL,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req, timeout=TIMEOUT)
    except Exception:
        pass  # Never block Droid if commentary server is down


if __name__ == "__main__":
    main()
