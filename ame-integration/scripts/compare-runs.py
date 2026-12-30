#!/usr/bin/env python3
"""逐阶段比较两个编译输出目录（例如两次 compile.py 的结果）。只读：先比 SHA-256，再对文本给出差异行数和第一处差异的行号。

    python3 -B ame-integration/scripts/compare-runs.py <目录 A> <目录 B> [--json 输出文件]

判定：identical = 逐字节相同；path-only = 只有文件头里的本机路径不同；different = 其余情况（给出差异行数和第一处差异）。
它只比较文本和字节，不判断两个“different”的结果在语义上是否等价。
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
from pathlib import Path
import re


STAGES = ("kernel.tir", "01_lowered.tir", "kernel.mlir", "linalg.mlir", "kernel.ame.mlir", "01_ame_lowered.mlir", "02_llvm.mlir",
          "03_kernel.ll", "04_kernel.o", "04_kernel.s", "05_kernel.dis", "driver.o", "start.o", "guest_write.o", "pre_split.elf",
          "pre_big_fuse.elf", "06_linked.dis")
TEXT = {"kernel.tir", "01_lowered.tir", "kernel.mlir", "linalg.mlir", "kernel.ame.mlir", "01_ame_lowered.mlir", "02_llvm.mlir",
        "03_kernel.ll", "04_kernel.s", "05_kernel.dis", "06_linked.dis"}
# 汇编与反汇编文件头里随本机路径变化、与生成代码无关的行。
HEADER = re.compile(r'^\s*(?:\.file\s"|\.ident\s"|\.section\s+"\.debug|\S+:\s+file format|//\s+/\S|/\*\s+/\S|\S+\.(?:o|elf)\s*:\s*$)')


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def body(name, path):
    lines = path.read_text(errors="replace").splitlines()
    if not name.endswith((".s", ".dis")):
        return lines
    kept = [line for line in lines if not HEADER.match(line)]
    while kept and not kept[0]:              # objdump 输出开头的空行取决于写文件的方式
        kept.pop(0)
    return kept


def compare(name, left, right):
    row = {"stage": name, "bytes": [left.stat().st_size, right.stat().st_size], "sha256": [digest(left), digest(right)]}
    if row["sha256"][0] == row["sha256"][1]:
        return {**row, "verdict": "identical"}
    if name not in TEXT:
        return {**row, "verdict": "different"}
    a, b = body(name, left), body(name, right)
    if a == b:
        return {**row, "verdict": "path-only", "note": "去掉文件头里的路径行之后逐行相同"}
    changed, first = 0, None
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            changed += max(i2 - i1, j2 - j1)
            first = first or {"a_line": i1 + 1, "b_line": j1 + 1, "a": a[i1][:160] if i1 < len(a) else "", "b": b[j1][:160] if j1 < len(b) else ""}
    return {**row, "verdict": "different", "lines_a": len(a), "lines_b": len(b), "changed_lines": changed, "first_difference": first}


def run(left, right, out):
    names = [n for n in STAGES if (left / n).is_file() and (right / n).is_file()]
    if not names:
        raise ValueError("两个目录没有可比较的同名阶段文件")
    rows = [compare(n, left / n, right / n) for n in names]
    for row in rows:
        detail = "" if row["verdict"] in ("identical", "path-only") else f"  差异 {row.get('changed_lines', '?')} 行，第一处 A:{row['first_difference']['a_line']} B:{row['first_difference']['b_line']}" if "first_difference" in row else ""
        print(f"{row['stage']:22s} {row['verdict']:10s} {row['bytes'][0]:>10,} / {row['bytes'][1]:>10,} B{detail}")
    summary = {kind: [r["stage"] for r in rows if r["verdict"] == kind] for kind in ("identical", "path-only", "different")}
    print("合计：", {k: len(v) for k, v in summary.items()})
    if out:
        with out.open("x", encoding="utf-8") as stream:
            json.dump({"a": str(left), "b": str(right), "rows": rows, "summary": summary}, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("left", type=Path)
    parser.add_argument("right", type=Path)
    parser.add_argument("--json", type=Path, help="把逐阶段的字节数、SHA-256 和判定写成新文件")
    args = parser.parse_args()
    try:
        run(args.left.resolve(strict=True), args.right.resolve(strict=True), args.json)
    except (OSError, ValueError) as exc:
        raise SystemExit(f"比较失败：{exc}") from None


if __name__ == "__main__":
    main()
