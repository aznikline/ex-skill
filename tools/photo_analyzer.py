#!/usr/bin/env python3
"""照片元信息分析器."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

try:
    from PIL import Image
    from PIL.ExifTags import GPSTAGS, TAGS

    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def convert_to_degrees(value) -> float:
    """将 EXIF GPS 坐标转换为十进制度。"""
    degrees, minutes, seconds = value
    return float(degrees) + float(minutes) / 60 + float(seconds) / 3600


def get_exif_data(image_path: str) -> dict:
    """提取单张图片的 EXIF 信息。"""
    if not HAS_PIL:
        return {"file": os.path.basename(image_path), "error": "Pillow 未安装，无法读取 EXIF"}

    try:
        with Image.open(image_path) as image:
            exif_raw = image.getexif()
        if not exif_raw:
            return {"file": os.path.basename(image_path)}

        exif = {}
        for tag_id, value in exif_raw.items():
            exif[TAGS.get(tag_id, tag_id)] = value

        result = {"file": os.path.basename(image_path), "path": image_path}
        date_taken = exif.get("DateTimeOriginal") or exif.get("DateTime")
        if date_taken:
            result["date_taken"] = str(date_taken)

        gps_info = exif.get("GPSInfo")
        if gps_info:
            gps_data = {GPSTAGS.get(key, key): gps_info[key] for key in gps_info}
            if "GPSLatitude" in gps_data and "GPSLongitude" in gps_data:
                lat = convert_to_degrees(gps_data["GPSLatitude"])
                lon = convert_to_degrees(gps_data["GPSLongitude"])
                if gps_data.get("GPSLatitudeRef") == "S":
                    lat = -lat
                if gps_data.get("GPSLongitudeRef") == "W":
                    lon = -lon
                result["gps"] = {"lat": lat, "lon": lon}

        return result
    except Exception as exc:
        return {"file": os.path.basename(image_path), "error": str(exc)}


def main() -> None:
    parser = argparse.ArgumentParser(description="照片元信息分析器")
    parser.add_argument("--dir", required=True, help="照片目录")
    parser.add_argument("--output", required=True, help="输出文件路径")
    args = parser.parse_args()

    if not os.path.isdir(args.dir):
        print(f"错误：目录不存在 {args.dir}", file=sys.stderr)
        sys.exit(1)

    image_exts = {".jpg", ".jpeg", ".png", ".heic", ".heif"}
    photos = []
    for root, _dirs, filenames in os.walk(args.dir):
        for filename in sorted(filenames):
            if Path(filename).suffix.lower() in image_exts:
                photos.append(get_exif_data(os.path.join(root, filename)))

    dated_photos = sorted(
        [photo for photo in photos if photo.get("date_taken")],
        key=lambda item: item["date_taken"],
    )
    undated_photos = [photo for photo in photos if not photo.get("date_taken")]

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        file.write("# 照片时间线分析\n\n")
        file.write(f"扫描目录：{args.dir}\n")
        file.write(f"总照片数：{len(photos)}\n")
        file.write(f"有时间信息：{len(dated_photos)}\n")
        file.write(f"有位置信息：{len([photo for photo in photos if photo.get('gps')])}\n\n")
        if dated_photos:
            file.write("## 时间线\n\n")
            for photo in dated_photos:
                line = f"- **{photo['date_taken'][:10]}** — {photo['file']}"
                if photo.get("gps"):
                    line += f" (GPS: {photo['gps']['lat']:.4f}, {photo['gps']['lon']:.4f})"
                file.write(line + "\n")
            file.write("\n")
        if undated_photos:
            file.write(f"## 无时间信息的照片（{len(undated_photos)} 张）\n\n")
            for photo in undated_photos:
                file.write(f"- {photo.get('file', photo.get('path', 'unknown'))}\n")
        if not HAS_PIL:
            file.write("\n⚠️ Pillow 未安装，仅列出文件。安装方法：pip install Pillow\n")

    print(f"分析完成，结果已写入 {args.output}")


if __name__ == "__main__":
    main()
