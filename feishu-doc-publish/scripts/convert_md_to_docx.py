#!/usr/bin/env python3
"""
Convert Markdown to DOCX with better fidelity using pandoc.

Usage:
  python3 convert_md_to_docx.py \
    --input /abs/path/to/a.md \
    --output /abs/path/to/a.docx
"""

import argparse
from pathlib import Path

import pypandoc


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert markdown to docx.")
    parser.add_argument("--input", required=True, help="Absolute path to markdown file")
    parser.add_argument("--output", required=True, help="Absolute path to output docx file")
    parser.add_argument("--toc", action="store_true", help="Include table of contents")
    parser.add_argument("--toc-depth", type=int, default=2)
    args = parser.parse_args()

    src = Path(args.input).resolve()
    out = Path(args.output).resolve()
    if not src.exists():
        raise FileNotFoundError(src)

    extra_args = ["--resource-path", str(src.parent), "--wrap=preserve"]
    if args.toc:
        extra_args += ["--toc", f"--toc-depth={args.toc_depth}"]

    pypandoc.convert_file(
        str(src),
        "docx",
        format="gfm",
        outputfile=str(out),
        extra_args=extra_args,
    )
    print("DOCX:", out)


if __name__ == "__main__":
    main()
