#!/usr/bin/env python3
"""把长 PDF 按页拆成小块文本，便于交给 AI 分批处理。

用法:
    python3 split_pdf.py 文档.pdf
    python3 split_pdf.py 文档.pdf --chunk 20 --out ./split

依赖: pip install pymupdf
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser(description="长 PDF 拆页为文本块")
    ap.add_argument("pdf", help="源 PDF 路径")
    ap.add_argument("--chunk", type=int, default=10, help="每块页数（默认 10）")
    ap.add_argument("--out", default="split", help="输出目录（默认 ./split）")
    args = ap.parse_args()

    try:
        import pymupdf
    except ImportError:
        print("缺依赖，请先安装：pip install pymupdf", file=sys.stderr)
        return 1

    src = Path(args.pdf)
    if not src.exists():
        print(f"文件不存在：{src}", file=sys.stderr)
        return 1

    doc = pymupdf.open(src)
    total = len(doc)
    if total == 0:
        print("这份 PDF 没有页面", file=sys.stderr)
        return 1

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    print(f"源文件：{src.name}（{total} 页）")
    print(f"分块大小：{args.chunk} 页\n")

    empty = 0
    for i in range(0, total, args.chunk):
        end = min(i + args.chunk, total)
        text = "".join(doc[j].get_text() for j in range(i, end))
        name = f"p{i + 1:03d}-{end:03d}.txt"
        (out / name).write_text(text, encoding="utf-8")
        flag = ""
        if len(text.strip()) < 50:
            flag = "  ← 内容极少，可能是扫描件（无文字层）"
            empty += 1
        print(f"  {name}  {len(text):>6} 字符{flag}")

    doc.close()
    print(f"\n完成，输出目录：{out.resolve()}")

    if empty == total // args.chunk + (1 if total % args.chunk else 0):
        print("\n⚠ 所有分块都没有文字，这份 PDF 很可能是扫描件。")
        print("  需要先做 OCR，或改用图像识别的方式处理。")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
