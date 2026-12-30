"""Export what the official TileLang-RISCV compiler emits for one operator specialisation.

Mirrors examples/riscv/bosc_ztt_v0_6_gem5/export.py from tilelang-riscv: the only compile
call is ``tilelang.lower(func, target="riscv")`` and ``artifact.kernel_source`` is saved
verbatim.  No upstream operator source is modified; the specialisation arguments are the
ones listed in VARIANTS and echoed verbatim into meta.json.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import tilelang
from tilelang import language as T
from tile_kernels.mhc.pre_big_fuse_kernel import _mhc_pre_big_fuse
from tile_kernels.mhc.pre_split_mixes_kernel import _mhc_pre_split_mixes_fwd

VARIANTS = {
    "pre_split_mixes": {
        # Official TileKernels benchmark scalars (inputs/tilekernels_cases.json):
        # mhc_post_mult_value=2, mhc_pre_eps=0.01, mhc_mult=4. token_block_size=32 is the
        # non-Ascend dispatcher value in mhc_pre_split_mixes_fwd.
        "bench32": (
            lambda: _mhc_pre_split_mixes_fwd.get_tir(4, 2.0, 1e-2, 32, T.float32),
            "benchmark scalars (mult=4, post_mult=2.0, pre_eps=1e-2), token_block_size=32 (dispatcher value)",
        ),
        # Same scalars with the block size of the project's 000 baseline (2 tokens).
        "bench2": (
            lambda: _mhc_pre_split_mixes_fwd.get_tir(4, 2.0, 1e-2, 2, T.float32),
            "benchmark scalars (mult=4, post_mult=2.0, pre_eps=1e-2), token_block_size=2",
        ),
        # Arguments of tilelang-riscv's own runtime test
        # testing/python/riscv/TileKernels/test_pre_split_mixes_kernel.py.
        "test2": (
            lambda: _mhc_pre_split_mixes_fwd.get_tir(4, 2.0, 1e-6, 2, T.float32),
            "tilelang-riscv runtime test arguments (mult=4, post_mult=2.0, pre_eps=1e-6, token_block_size=2)",
        ),
    },
    "pre_big_fuse": {
        # Official TileKernels benchmark cases: n_splits=16, mhc_mult=4, rms/pre/sinkhorn
        # eps=1e-6, post_mult=1, sinkhorn_repeat=10; hidden_size per case.
        "bench4096": (
            lambda: _mhc_pre_big_fuse.get_tir(4096, 1e-6, 1e-6, 1e-6, 1.0, 10, 16, 4),
            "benchmark scalars (eps=1e-6, post_mult=1.0, repeat=10, n_splits=16, mult=4), hidden_size=4096",
        ),
        "bench5120": (
            lambda: _mhc_pre_big_fuse.get_tir(5120, 1e-6, 1e-6, 1e-6, 1.0, 10, 16, 4),
            "benchmark scalars (eps=1e-6, post_mult=1.0, repeat=10, n_splits=16, mult=4), hidden_size=5120",
        ),
        "bench7168": (
            lambda: _mhc_pre_big_fuse.get_tir(7168, 1e-6, 1e-6, 1e-6, 1.0, 10, 16, 4),
            "benchmark scalars (eps=1e-6, post_mult=1.0, repeat=10, n_splits=16, mult=4), hidden_size=7168",
        ),
        # Arguments of tilelang-riscv's own runtime test
        # testing/python/riscv/TileKernels/test_pre_big_fuse_kernel.py.
        "test8": (
            lambda: _mhc_pre_big_fuse.get_tir(8, 1e-5, 1e-6, 1e-6, 2.0, 2, 1, 4),
            "tilelang-riscv runtime test arguments (hidden=8, rms_eps=1e-5, pre_eps=1e-6, sinkhorn_eps=1e-6, post_mult=2.0, repeat=2, n_splits=1, mult=4)",
        ),
    },
}

# Positional argument names of the two upstream generators, for the record.
SIGNATURES = {
    "pre_split_mixes": ["mhc_mult", "mhc_post_mult_value", "mhc_pre_eps", "token_block_size", "dtype"],
    "pre_big_fuse": ["hidden_size", "rms_eps", "mhc_pre_eps", "mhc_sinkhorn_eps", "mhc_post_mult_value",
                     "sinkhorn_repeat", "n_splits", "mhc_mult"],
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--op", required=True, choices=sorted(VARIANTS))
    parser.add_argument("--variant", required=True)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()

    build, note = VARIANTS[args.op][args.variant]
    func = build()
    artifact = tilelang.lower(func, target="riscv")
    if "Placeholder MLIR" in artifact.kernel_source:
        raise RuntimeError("TileLang needs TILELANG_RISCV_MLIR_MODE=ON")

    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "kernel.tir").write_text(func.script() + "\n")
    (args.out / "kernel.mlir").write_text(artifact.kernel_source)
    (args.out / "01_lowered.tir").write_text(artifact.device_mod.script() + "\n")

    # Dynamic extents appear as tir.Var (e.g. num_tokens); keep their printed form.
    buffers = {p.name: [[str(s) for s in b.shape], str(b.dtype)] for p, b in func.buffer_map.items()}
    meta = {
        "op": args.op,
        "variant": args.variant,
        "specialisation": note,
        "generator_signature": SIGNATURES[args.op],
        "target": "riscv",
        "compile_call": "tilelang.lower(func, target='riscv') -> artifact.kernel_source",
        "tilelang_file": tilelang.__file__,
        "tilelang_version": tilelang.__version__,
        "global_symbol": func.attrs["global_symbol"],
        "buffers": buffers,
        "files": {n: hashlib.sha256((args.out / n).read_bytes()).hexdigest()
                  for n in ("kernel.tir", "kernel.mlir", "01_lowered.tir")},
    }
    (args.out / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
    (args.out / "environment.json").write_text(json.dumps(environment(), indent=2) + "\n")
    print(json.dumps(meta, indent=2))
    return 0


def environment() -> dict:
    """这次导出实际使用的环境：import 的 tilelang / tvm、加载进本进程的编译器库及其 SHA-256、相关包的版本。

    与 toolchain.py 的 runtime 核对用的是同一个办法（/proc/self/maps）。调用方拿它与配置给出的库目录比较，
    确认这次编译实际加载的就是登记的那一套，而不是别的安装里的同名库。
    """
    import importlib.metadata

    import tvm

    mapped = {}
    for line in Path("/proc/self/maps").read_text().splitlines():
        parts = line.split(None, 5)
        if len(parts) == 6 and "/" in parts[5]:
            mapped[parts[5]] = None
    keys = ("libtilelang", "libtvm", "tilelang_cython_wrapper", "libLLVM", "libMLIR", "libBuddy")
    loaded = {}
    for path in sorted(mapped):
        if not any(key in path for key in keys):
            continue
        try:
            with open(path, "rb") as handle:
                loaded[path] = {"sha256": hashlib.file_digest(handle, "sha256").hexdigest()}
        except OSError as error:
            loaded[path] = {"error": str(error)}
    out = {"executable": sys.executable, "python": sys.version.split()[0],
           "tilelang_file": tilelang.__file__, "tilelang_version": tilelang.__version__, "tvm_file": tvm.__file__,
           "packages": {}, "loaded_libraries": loaded}
    # 这次导出实际 import 的官方算子源码：tile_kernels 从哪里来，两个算子模块的文件和内容。compile.py 拿它与配置的源码树、
    # 与用户指定的官方提交比较（toolchain.py 的 OPERATOR_BLOBS），不对就停止编译。
    out["tile_kernels_file"] = sys.modules["tile_kernels"].__file__
    out["operator_modules"] = {}
    for name in ("pre_split_mixes_kernel", "pre_big_fuse_kernel"):
        module_path = Path(sys.modules[f"tile_kernels.mhc.{name}"].__file__)
        content = module_path.read_bytes()
        out["operator_modules"][name] = {"path": str(module_path), "sha256": hashlib.sha256(content).hexdigest(),
                                         "bytes": len(content), "crlf_lines": content.count(b"\r\n")}
    for name in ("apache-tvm-ffi", "tvm-ffi", "torch", "numpy", "z3-solver"):
        try:
            out["packages"][name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            pass
    return out


if __name__ == "__main__":
    sys.exit(main())
