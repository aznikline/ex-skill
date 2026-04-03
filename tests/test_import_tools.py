import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
PYTHON = sys.executable


class ImportToolTests(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [PYTHON, *args],
            cwd=REPO_ROOT,
            text=True,
            capture_output=True,
        )

    def test_qq_parser_extracts_target_messages(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            input_path = tmpdir / "qq.txt"
            output_path = tmpdir / "qq_out.txt"
            input_path.write_text(
                "\n".join(
                    [
                        "2024-01-15 20:30:45 Alice(123456)",
                        "今天好累",
                        "",
                        "2024-01-15 20:31:02 我(654321)",
                        "怎么了",
                    ]
                ),
                encoding="utf-8",
            )

            result = self.run_cli(
                "tools/qq_parser.py",
                "--file",
                str(input_path),
                "--target",
                "Alice",
                "--output",
                str(output_path),
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(output_path.exists())
            self.assertIn("ta的消息数：1", output_path.read_text(encoding="utf-8"))

    def test_social_parser_lists_images_and_texts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            social_dir = tmpdir / "social"
            social_dir.mkdir()
            (social_dir / "post.txt").write_text("今天很开心", encoding="utf-8")
            (social_dir / "photo.jpg").write_bytes(b"fake-image")
            output_path = tmpdir / "social_out.txt"

            result = self.run_cli(
                "tools/social_parser.py",
                "--dir",
                str(social_dir),
                "--output",
                str(output_path),
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            content = output_path.read_text(encoding="utf-8")
            self.assertIn("图片文件：1 个", content)
            self.assertIn("文本文件：1 个", content)


if __name__ == "__main__":
    unittest.main()
