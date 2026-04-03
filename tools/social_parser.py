#!/usr/bin/env python3
"""社交媒体内容扫描器."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


def scan_directory(dir_path: str) -> dict[str, list[str]]:
    """扫描目录并按文件类型分类。"""
    files = {"images": [], "texts": [], "other": []}
    image_exts = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"}
    text_exts = {".txt", ".md", ".json", ".csv"}

    for root, _dirs, filenames in os.walk(dir_path):
        for filename in filenames:
            full_path = os.path.join(root, filename)
            ext = Path(filename).suffix.lower()
            if ext in image_exts:
                files["images"].append(full_path)
            elif ext in text_exts:
                files["texts"].append(full_path)
            else:
                files["other"].append(full_path)

    return files


def main() -> None:
    parser = argparse.ArgumentParser(description="社交媒体内容扫描器")
    parser.add_argument("--dir", required=True, help="截图/文件目录")
    parser.add_argument("--output", required=True, help="输出文件路径")
    args = parser.parse_args()

    if not os.path.isdir(args.dir):
        print(f"错误：目录不存在 {args.dir}", file=sys.stderr)
        sys.exit(1)

    files = scan_directory(args.dir)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        file.write("# 社交媒体内容扫描结果\n\n")
        file.write(f"扫描目录：{args.dir}\n\n")
        file.write("## 文件统计\n")
        file.write(f"- 图片文件：{len(files['images'])} 个\n")
        file.write(f"- 文本文件：{len(files['texts'])} 个\n")
        file.write(f"- 其他文件：{len(files['other'])} 个\n\n")
        if files["images"]:
            file.write("## 图片列表（需用 Read 工具逐一查看）\n")
            for image in sorted(files["images"]):
                file.write(f"- {image}\n")
            file.write("\n")
        if files["texts"]:
            file.write("## 文本内容\n")
            for text_path in sorted(files["texts"]):
                file.write(f"\n### {os.path.basename(text_path)}\n")
                try:
                    content = Path(text_path).read_text(encoding="utf-8", errors="ignore")
                except OSError as exc:
                    file.write(f"读取失败：{exc}\n")
                    continue
                file.write(f"```\n{content[:5000]}\n```\n")

    print(f"扫描完成，结果已写入 {args.output}")
    print("提示：图片截图需使用 Read 工具查看，本工具仅列出文件路径")


if __name__ == "__main__":
    main()
