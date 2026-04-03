#!/usr/bin/env python3
"""QQ 聊天记录解析器."""

from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path


def parse_qq_txt(file_path: str, target_name: str) -> dict:
    """解析 QQ 导出的 txt 格式。"""
    messages = []
    current_msg = None
    msg_pattern = re.compile(
        r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\s+(.+?)(?:\((\d+)\))?\s*$"
    )

    with open(file_path, "r", encoding="utf-8", errors="ignore") as file:
        for raw_line in file:
            line = raw_line.rstrip("\n")
            match = msg_pattern.match(line)
            if match:
                if current_msg:
                    messages.append(current_msg)
                timestamp, sender, _qq_number = match.groups()
                current_msg = {
                    "timestamp": timestamp,
                    "sender": sender.strip(),
                    "content": "",
                }
            elif current_msg and line.strip() and not line.startswith("==="):
                if current_msg["content"]:
                    current_msg["content"] += "\n"
                current_msg["content"] += line

    if current_msg:
        messages.append(current_msg)

    target_messages = [message for message in messages if target_name in message["sender"]]
    return {
        "total_messages": len(messages),
        "target_messages": len(target_messages),
        "sample_messages": [
            message["content"] for message in target_messages[:50] if message["content"]
        ],
    }


def parse_qq_mht(file_path: str) -> dict:
    """解析 QQ 导出的 mht/mhtml 格式。"""
    content = Path(file_path).read_text(encoding="utf-8", errors="ignore")
    clean_text = re.sub(r"<[^>]+>", "\n", content)
    clean_text = re.sub(r"\n{3,}", "\n\n", clean_text)
    return {"raw_text": clean_text[:20000]}


def main() -> None:
    parser = argparse.ArgumentParser(description="QQ 聊天记录解析器")
    parser.add_argument("--file", required=True, help="输入文件路径")
    parser.add_argument("--target", required=True, help="前任的名字/昵称")
    parser.add_argument("--output", required=True, help="输出文件路径")
    args = parser.parse_args()

    if not os.path.exists(args.file):
        print(f"错误：文件不存在 {args.file}", file=sys.stderr)
        sys.exit(1)

    ext = Path(args.file).suffix.lower()
    result = parse_qq_mht(args.file) if ext in {".mht", ".mhtml"} else parse_qq_txt(args.file, args.target)

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        file.write(f"# QQ 聊天记录分析 — {args.target}\n\n")
        file.write(f"总消息数：{result.get('total_messages', 'N/A')}\n")
        file.write(f"ta的消息数：{result.get('target_messages', 'N/A')}\n\n")
        if result.get("sample_messages"):
            file.write("## 消息样本\n")
            for index, message in enumerate(result["sample_messages"], start=1):
                file.write(f"{index}. {message}\n")
        elif result.get("raw_text"):
            file.write("## 原始文本（截取）\n\n")
            file.write(result["raw_text"][:10000])

    print(f"分析完成，结果已写入 {args.output}")


if __name__ == "__main__":
    main()
