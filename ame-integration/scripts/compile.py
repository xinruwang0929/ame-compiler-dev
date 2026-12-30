#!/usr/bin/env python3
"""编译官方 MHC 算子：TileLang → Linalg → AME → LLVM IR → RV64 Ztt；可选只链接 ELF。不会执行 ELF。"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess

import ame_ops
from common import (INTEGRATION, VERSIONS, buddy_prefix, cli_error, frontend_build, frontend_python, invoke,
                    link_tool, llvm, new_dir, sha, work_root, write_json)

CASES = {
    "pre_split_mixes": ("bench32", "tilekernels-n512", "mhc_pre_split_mixes_fwd_kernel", "pre_split.elf"),
    "pre_big_fuse": ("bench4096", "tilekernels-n512-h4096", "mhc_pre_big_fuse", "pre_big_fuse.elf"),
}
STAGE02 = ("--convert-linalg-to-loops", "--convert-scf-to-cf", "--expand-strided-metadata", "--lower-affine",
           "--convert-math-to-libm", "--convert-math-to-llvm", "--convert-arith-to-llvm", "--convert-cf-to-llvm",
           "--convert-func-to-llvm", "--finalize-memref-to-llvm", "--reconcile-unrealized-casts")


def record(path):
    return json.loads(path.read_text(encoding="utf-8"))


def input_manifest(folder, op):
    """用例定义和每个张量都必须与归档相同；生成张量时用的 NumPy 版可以不同，但张量要逐字节相同。"""
    case = CASES[op][1]
    manifest = record(folder / "manifest.json")
    expected = record(INTEGRATION / "inputs" / op / case / "manifest.json")
    if {k: v for k, v in manifest.items() if k != "numpy_version"} != {k: v for k, v in expected.items() if k != "numpy_version"}:
        raise ValueError(f"用例的维度、标量、种子或张量元数据与归档不一致：{case}")
    for name, info in manifest["tensors"].items():
        path = folder / (name + ".bin")
        if path.stat().st_size != info["bytes"] or sha(path) != info["sha256"]:
            raise ValueError(f"输入校验失败（字节数或 SHA-256 与 manifest 不同）：{name}")
    return manifest


def write_header(path, folder, manifest):
    """移植自原 run_cases.py::write_header；保持输入绑定和 m5 ROI 标记的 ABI。"""
    lines = ["#define AME_MODEL_INPUTS 1"]
    for name, opcode in (("BEGIN", 0x5A), ("END", 0x5B)):
        asm = f"li a0, 0\nli a1, 0\n.word {0x7B | (opcode << 25):#x}"
        lines.append(f'#define AME_WORK_{name}() __asm__ volatile ({json.dumps(asm)} ::: "a0", "a1", "memory")')
    for name, data in manifest["tensors"].items():
        f = json.dumps(str(folder / (name + ".bin")), ensure_ascii=False)
        sym = f"ame_input_{name}"
        align = ".balign 2\n" if name == "residual" else ""
        asm = f".pushsection .rodata\n{align}.globl {sym}\n{sym}:\n.incbin {f}\n.popsection\n"
        lines += [f'/* {name} SHA-256: {data["sha256"]} */', f"__asm__({json.dumps(asm, ensure_ascii=False)});",
                  f'extern const unsigned char {sym}[{data["bytes"]}];']
    lines.append('#define AME_COPY(dst, src) do { _Static_assert(sizeof(dst) == sizeof(ame_input_##src), "input size mismatch"); '
                 'unsigned char *bytes = (unsigned char *)&(dst); for (__SIZE_TYPE__ i = 0; i < sizeof(dst); ++i) bytes[i] = ame_input_##src[i]; } while (0)')
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def export_env(out, build, fr, ztt, prefix):
    snapshot = build / "src"
    lib = (build / "cmake/lib").resolve(strict=True)
    for name, expected in fr["products_sha256"].items():
        if sha(lib / name) != expected:
            raise ValueError(f"前端运行库已不同于构建记录：{name}")
    env = dict(os.environ)
    for key in ("PYTHONHOME", "LD_PRELOAD", "TVM_HOME", "TVM_LIBRARY_PATH"):
        env.pop(key, None)
    cache = out / "cache"
    cache.mkdir()
    env.update(PYTHONPATH=os.pathsep.join(map(str, (snapshot, snapshot / "3rdparty/TileKernels"))),
               LD_LIBRARY_PATH=os.pathsep.join((str(lib), fr["z3_lib"])), PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1",
               TVM_FFI_DISABLE_TORCH_C_DLPACK="1", TILELANG_DISABLE_CACHE="1", USE_CUDA="OFF", USE_ROCM="OFF",
               TILELANG_RISCV_LLVM_ROOT=str(ztt), TILELANG_RISCV_BUDDY_ROOT=str(prefix),
               TILELANG_CACHE_DIR=str(cache / "tilelang"), TVM_FFI_CACHE_DIR=str(cache / "tvm"), TMPDIR=str(cache))
    return env


def check_export(out, build, fr):
    observed = record(out / "environment.json")
    mirror = (build / "src").resolve()
    for key, root in {"tilelang_file": mirror / "tilelang", "tvm_file": mirror / "3rdparty/tvm",
                      "tile_kernels_file": mirror / "3rdparty/TileKernels"}.items():
        if not Path(observed[key]).resolve().is_relative_to(root):
            raise ValueError(f"导出加载了其它安装中的 {key}")
    mirror_ops = mirror / "3rdparty/TileKernels/tile_kernels/mhc"
    for name, expected in VERSIONS["tilelang"]["operator_sha256"].items():
        mod = observed["operator_modules"][name]
        if Path(mod["path"]).resolve() != mirror_ops / f"{name}.py" or mod["sha256"] != expected:
            raise ValueError(f"导出的算子不是锁定的官方源码：{name}")
    seen = set()
    for path, data in observed["loaded_libraries"].items():
        p = Path(path).resolve()
        if p.name.startswith("libtvm_ffi"):
            continue  # 原记录允许由独立的 TVM FFI Python 包提供。
        if p.parent != (build / "cmake/lib").resolve() or fr["products_sha256"].get(p.name) != data.get("sha256"):
            raise ValueError(f"导出进程混用了库：{p.name}")
        seen.add(p.name)
    if not {"libtilelang.so", "libtvm.so"} <= seen:
        raise ValueError("无法确认实际加载了本次构建的 TileLang 与 TVM")


def link_elf(out, ztt, linker, op, folder, manifest, elf, feature):
    headers = out / "inputs.h"
    write_header(headers, folder, manifest)
    kernels = INTEGRATION / "kernels"
    clang, mc = (ztt / "bin" / n for n in ("clang", "llvm-mc"))
    if op == "pre_split_mixes":
        pre = ["-include", kernels / op / "input-values.h", f"-DAME_TOKENS={manifest['tokens']}", "-DAME_INPUT_PROFILE=0"]
        post = []
    else:
        pre = []
        post = [f"-DBIG_FUSE_SPLITS={manifest['splits']}", f"-DBIG_FUSE_TOKENS={manifest['tokens']}",
                f"-DBIG_FUSE_HIDDEN={manifest['hidden']}", "-DBIG_FUSE_PROFILE=0"]
    resources = Path(invoke(clang, "-print-resource-dir", capture=True)) / "include"
    invoke(clang, "--target=riscv64-unknown-linux-gnu", "-march=rv64gc", "-mabi=lp64d", *pre,
           "-nostdinc", "-isystem", resources, "-O2", "-ffreestanding", "-fno-builtin", "-ffp-contract=off", "-fno-pic", "-fno-pie",
           *post, "-include", headers, "-DAME_OFFICIAL_BASE", "-c", kernels / op / "gem5_driver.c", "-o", out / "driver.o")
    for src, dest in (("runtime/demo-start.S", "start.o"), ("pre_split_mixes/guest_write.S", "guest_write.o")):
        invoke(mc, "-triple=riscv64", f"-mattr={feature}", "-target-abi=lp64d", "-filetype=obj", kernels / src, "-o", out / dest)
    invoke(linker, "-m", "elf64lriscv", "-static", "-e", "_start", "--no-relax",
           *(out / n for n in ("start.o", "guest_write.o", "driver.o", "04_kernel.o")), "-o", out / elf)


def run(args):
    variant, _, kernel_symbol, elf = CASES[args.op]
    kind = args.backend
    ztt, ztt_prints = llvm("buddy_ztt")
    build, prefix = frontend_build(), buddy_prefix(kind)
    fr, br = (record(p / "identity.json") for p in (build, prefix))
    if br["commit"] != VERSIONS["buddy"][kind]["commit"] or br["actual_llvm"] != ztt_prints:
        raise ValueError("Buddy 版本或构建时的实际 LLVM 与锁不符")
    if fr["frontend_llvm"] != llvm("frontend_mlir")[1]:
        raise ValueError("前端构建时使用的前端 LLVM 与当前 AME_FRONTEND_LLVM 不同")
    tools = ("buddy-opt", "buddy-translate", "buddy-llc")
    opt, trans, llc = (prefix / "bin" / x for x in tools)
    for path in (opt, trans, llc):
        if sha(path) != br["products_sha256"][path.name]:
            raise ValueError(f"Buddy 工具已改变：{path.name}")
    python = frontend_python()
    if str(python) != fr["python"]:
        raise ValueError("AME_PYTHON 不是构建前端时使用的解释器入口")
    folder, manifest, linker, link_digest = (None,) * 4
    if args.input_dir:
        folder = args.input_dir.resolve(strict=True)
        manifest = input_manifest(folder, args.op)
        linker, link_digest = link_tool(args.allow_different_linker)
    out = new_dir(args.out.resolve() if args.out.is_absolute() else work_root() / args.out)
    # -P：不把脚本所在目录放进 sys.path，避免集成脚本的名字遮蔽 TileLang/TVM 自己的模块；-s：不用用户 site-packages。
    invoke(python, "-P", "-s", "-B", INTEGRATION / "scripts/export_tilelang.py", "--op", args.op, "--variant", variant,
           "--out", out, env=export_env(out, build, fr, ztt, prefix))
    check_export(out, build, fr)
    target = VERSIONS["target"]
    feature = target["features"]
    invoke(opt, out / "kernel.mlir", "--canonicalize", "--cse", "--llvm-request-c-wrappers", "-o", out / "linalg.mlir")
    invoke(opt, out / "linalg.mlir", "--lower-linalg-to-ame=target=gem5", "-o", out / "kernel.ame.mlir")
    invoke(opt, out / "kernel.ame.mlir", "--lower-ame", "-o", out / "01_ame_lowered.mlir")
    invoke(opt, out / "01_ame_lowered.mlir", *STAGE02, "-o", out / "02_llvm.mlir")
    invoke(trans, "--buddy-to-llvmir", out / "02_llvm.mlir", "-o", out / "03_kernel.ll")
    opts = (f'-mtriple={target["triple"]}', f"-mattr={feature}", f'-target-abi={target["abi"]}', f'-code-model={target["code_model"]}', "-verify-machineinstrs")
    for filetype, ext in (("obj", "o"), ("asm", "s")):
        invoke(llc, out / "03_kernel.ll", *opts, f"-filetype={filetype}", "-o", out / f"04_kernel.{ext}")
    objdump = ztt / "bin/llvm-objdump"
    dis = invoke(objdump, "-dr", f"--mattr={feature}", out / "04_kernel.o", capture=True) + "\n"
    (out / "05_kernel.dis").write_text(dis, encoding="utf-8")
    functions = ame_ops.functions(dis)
    if kernel_symbol not in functions:
        raise ValueError(f"目标文件里没有内核函数 {kernel_symbol}；有的是 {list(functions)}")
    count = ame_ops.ztt_statistics(functions[kernel_symbol])
    if folder:
        link_elf(out, ztt, linker, args.op, folder, manifest, elf, feature)
        (out / "06_linked.dis").write_text(invoke(objdump, "-d", f"--mattr={feature}", out / elf, capture=True) + "\n", encoding="utf-8")
    write_json(out / "reproduction.json", {"frontend_commit": fr["commit"], "frontend": fr["frontend_llvm"], "buddy_commit": br["commit"],
                                          "backend_hashes": br["products_sha256"], "actual_llvm": ztt_prints, "pipeline": "p0", "target": target,
                                          "frontend_tree": fr.get("tree"), "case": manifest, "generator_numpy": manifest.get("numpy_version") if manifest else None,
                                          "linker_sha256": link_digest, "input_dir": str(folder) if folder else None,
                                          "linker_matches_archive": link_digest == VERSIONS["llvm"]["guest_linker"]["sha256"] if linker else None,
                                          "stats": {"ame_ops": dict(ame_ops.count_ame_ops((out / 'kernel.ame.mlir').read_text())),
                                                    "intrinsics": ame_ops.ztt_intrinsics((out / '03_kernel.ll').read_text()), "kernel_ztt": count},
                                          "files_sha256": {p.name: sha(p) for p in out.iterdir() if p.is_file()}})
    print(f"完成编译（未执行产物）：{out}；kernel Ztt 静态统计：{count['total']}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--op", required=True, choices=tuple(CASES))
    p.add_argument("--backend", choices=("old", "fp"), default="fp")
    p.add_argument("--out", type=Path, required=True, help="AME_WORK_ROOT 内尚未存在的输出目录；相对路径以该根为基准")
    p.add_argument("--input-dir", type=Path, help="提供对应的已校验用例后，编译 guest 驱动并生成 ELF；省略则只生成编译与反汇编产物")
    p.add_argument("--allow-different-linker", action="store_true", help="仅允许另一个链接器用于试验性链接，不承诺 ELF 或周期等价")
    args = p.parse_args()
    if args.allow_different_linker and not args.input_dir:
        p.error("--allow-different-linker 只用于 --input-dir")
    run(args)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        cli_error(exc)
