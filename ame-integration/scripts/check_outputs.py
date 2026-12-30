#!/usr/bin/env python3
"""对已有 pre_split_mixes 输出做独立的离线数值核对；不启动模拟器，不依赖 MutaKernel。"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from compile import input_manifest


def read_guest_output(log, rows, name, cols, np):
    prefix = name.encode("ascii") + b":"
    row = re.compile(rb"(?:[a-fA-F0-9]{8},){%d}[a-fA-F0-9]{8}" % (cols - 1))
    words = []
    with log.open("rb") as data:
        for line in data:
            if line.startswith(prefix):
                payload = line[len(prefix):].rstrip(b"\r\n")
                if len(words) >= rows or not row.fullmatch(payload):
                    raise ValueError(f"{name}: 多余或畸形输出")
                words.append(bytes.fromhex(payload.replace(b",", b" ").decode("ascii")))
    if len(words) != rows:
        raise ValueError(f"{name}: 输出行数 {len(words)} != {rows}")
    return np.frombuffer(b"".join(words), dtype=">f4").astype(np.float32).reshape(rows, cols)


def check(inputs, log):
    # Deliberately keep this separate from the historical MutaKernel verdict.
    # This reference expression and tolerance match the recorded FP32 case.
    import numpy as np
    import torch

    m = input_manifest(inputs, "pre_split_mixes")
    ts = {n: torch.from_numpy(np.fromfile(inputs / f"{n}.bin", dtype="<f4").reshape(t["shape"]))
          for n, t in m["tensors"].items()}
    scales = ts["mhc_scale"].repeat_interleave(torch.tensor([4, 4, 16]))
    affine = ts["input_mixes"] * scales + ts["mhc_base"]
    ss = m["scalars"]
    expected = {"pre": torch.sigmoid(affine[:, :4]) + ss["mhc_pre_eps"],
                "post": torch.sigmoid(affine[:, 4:8]) * ss["mhc_post_mult_value"], "comb": affine[:, 8:]}
    result = {}
    for n, target in expected.items():
        actual = torch.from_numpy(read_guest_output(log, m["tokens"], n, target.shape[1], np))
        finite = bool(torch.isfinite(actual).all() and torch.isfinite(target).all())
        result[n] = {"elements": target.numel(), "finite": finite,
                     "outside_tolerance": int((~torch.isclose(actual, target, rtol=2e-6, atol=2e-7, equal_nan=False)).sum()),
                     "bitwise_mismatches": int((actual.contiguous().view(torch.int32) != target.contiguous().view(torch.int32)).sum())}
    passed = all(k["finite"] and k["outside_tolerance"] == 0 for k in result.values())
    print(json.dumps({"source": "independent offline check, not the archived MutaKernel runner", "passed": passed, "outputs": result}, indent=2))
    return passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, required=True)
    parser.add_argument("--log", type=Path, required=True, help="已有 guest 文本输出，不需要运行 gem5")
    args = parser.parse_args()
    try:
        raise SystemExit(0 if check(args.input_dir, args.log) else 1)
    except (OSError, ValueError, ImportError) as exc:
        raise SystemExit(f"离线核对失败：{exc}") from None
