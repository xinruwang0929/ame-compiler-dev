#!/usr/bin/env python3
"""按已归档的 CMake 参数构建发布副本中的编译器，或登记已有的 Buddy 工具。不下载依赖、不启动仿真。
前端可以只做 CMake 配置检查（frontend --configure-only），用于确认新取得的 LLVM 能被 TileLang 的构建识别。"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

from common import (VERSIONS, buddy_prefix, cli_error, content_digest, env_path, frontend_build,
                    frontend_python, git, head, invoke, llvm, new_dir, sha, work_root, write_json)

TOOLS = ("buddy-opt", "buddy-translate", "buddy-llc")


def tilelang_source():
    """TileLang-RISCV 源码目录：本仓库不含源码，必须用 AME_TILELANG_SRC 指向 bootstrap-upstream.py 恢复出的目录。"""
    value = os.environ.get("AME_TILELANG_SRC")
    if not value:
        raise ValueError("请用 AME_TILELANG_SRC 指向恢复出的 TileLang-RISCV 源码目录（bootstrap-upstream.py 的 --dest）；本仓库不含编译器源码。")
    return Path(value).expanduser().resolve(strict=True)


def dependency_state(source, path, data):
    """依赖源码处于哪种状态。

    git      用 git 检出的子模块，HEAD 等于固定提交，嵌套子模块也都在固定版本上；
    content  没有做 git 检出的普通目录，内容与归档时记录的指纹逐文件相同；
    absent   可选依赖，目录为空。
    """
    entry = git(source, "ls-tree", "HEAD", "--", path).split()
    if len(entry) < 4 or entry[0] != "160000" or entry[2] != data["commit"]:
        raise ValueError(f"{path} 在父仓库里的 gitlink 不是锁定的 {data['commit']}")
    folder = source / path
    if (folder / ".git").exists():
        if head(folder) != data["commit"]:
            raise ValueError(f"{path} 必须检出至 {data['commit']}")
        rows = git(folder, "submodule", "status", "--recursive").splitlines()
        if any(row[:1] in "-+U" for row in rows):
            raise ValueError(f"{path} 的嵌套子模块没有全部位于锁定版本：{rows[:3]}")
        return "git"
    files, digest = content_digest(folder)
    if not files:
        if data["required"]:
            raise ValueError(f"{path} 是必需的依赖，但目录为空；按 README 取得 {data['commit']}")
        return "absent"
    if files != data.get("files") or digest != data.get("content_sha256"):
        raise ValueError(f"{path} 不是 git 检出，内容也与归档指纹不同（{files} 个文件）；请按固定提交检出")
    return "content"


def check_tilelang(source):
    commit = head(source)
    for line in git(source, "status", "--porcelain=v1", "--untracked-files=normal").splitlines():
        name = line[2:].strip()              # 状态码占前两列；capture 会去掉整段输出首尾的空白，所以这里不能再按固定下标取名字
        if not (name.startswith("ame-integration/") or name in ("README.md", ".gitignore")):
            raise ValueError(f"源码树里有会影响编译器的未提交改动，请先提交或还原：{line}")
    states = {path: dependency_state(source, path, data) for path, data in VERSIONS["tilelang"]["submodules"].items()}
    operators = source / "3rdparty/TileKernels/tile_kernels/mhc"
    for name, expected in VERSIONS["tilelang"]["operator_sha256"].items():
        if sha(operators / f"{name}.py") != expected:
            raise ValueError(f"官方算子源码哈希不匹配：{name}")
    return {"commit": commit, "tree": git(source, "rev-parse", "HEAD^{tree}"), "submodules": states}


def build_frontend(jobs, configure_only=False):
    """configure_only=True 时只运行 CMake 配置并核对它找到的前端 LLVM，不编译；结果写到 configure-check.json。"""
    source = tilelang_source()
    root = work_root()
    if root.is_relative_to(source) and root != source / ".ame-work":
        raise ValueError("源码树内的工作根只允许 .ame-work；否则请把 AME_WORK_ROOT 放到源码树之外。")
    identity = check_tilelang(source)
    dev, fingerprints = llvm("frontend_mlir")
    python = frontend_python()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1")
    for name in ("PYTHONPATH", "PYTHONHOME", "LD_LIBRARY_PATH", "LD_PRELOAD", "CMAKE_PREFIX_PATH", "CMAKE_TOOLCHAIN_FILE",
                 "LLVM_DIR", "MLIR_DIR", "Clang_DIR"):   # 前端构建只认 -DTILELANG_RISCV_LLVM_ROOT 指定的那一套 LLVM
        env.pop(name, None)
    env["PATH"] = str(python.parent) + os.pathsep + env["PATH"]
    z3 = invoke(python, "-I", "-B", "-c", "import z3; print(z3.__path__[0])", env=env, capture=True).splitlines()[-1]
    dst = new_dir(frontend_build())
    mirror, cmake = dst / "src", dst / "cmake"
    # 与归档做法相同：从不带 .git 的源码镜像配置，避免 CMake 自动初始化全部子模块；
    # 集成目录、工作根和任何既有构建产物都不进入镜像。
    invoke("rsync", "-a", "--exclude=.git", "--exclude=/.ame-work/", "--exclude=/ame-integration/", "--exclude=/build/",
           "--exclude=/dist/", "--exclude=__pycache__/", "--exclude=.venv/", "--exclude=.env", str(source) + "/", mirror)
    args = ["-DCMAKE_BUILD_TYPE=Release", "-DCMAKE_C_COMPILER=gcc", "-DCMAKE_CXX_COMPILER=g++", f"-DPython_EXECUTABLE={python}",
            "-DUSE_CUDA=OFF", "-DUSE_ROCM=OFF", "-DUSE_METAL=OFF", "-DTILELANG_RISCV_MLIR_MODE=ON", f"-DTILELANG_RISCV_LLVM_ROOT={dev}",
            "-DUSE_LIBBACKTRACE=OFF", "-DUSE_Z3=ON", "-DUSE_PYPI_Z3=ON", f"-DZ3_ROOT={z3}",
            f"-DZ3_INCLUDE_DIR={z3}/include", f"-DZ3_LIBRARY={z3}/lib/libz3.so"]
    started = time.monotonic()
    invoke("cmake", "-G", "Ninja", "-S", mirror, "-B", cmake, *args, env=env, log=dst / "configure.log")
    seconds = round(time.monotonic() - started)
    # CMake 除了 CMake 参数，还会看环境变量 TILELANG_RISCV_LLVM_ROOT 和源码树旁边的目录；以日志里报告的为准。
    found = [line.split(":", 1)[1].strip() for line in (dst / "configure.log").read_text(encoding="utf-8", errors="replace").splitlines()
             if "Using LLVM/MLIR toolchain for riscv:" in line]
    if not found or Path(found[-1]).resolve() != dev:
        raise ValueError(f"CMake 实际找到的 LLVM/MLIR 是 {found[-1] if found else '（未找到）'}，不是 AME_FRONTEND_LLVM 指定的 {dev}")
    if configure_only:
        write_json(dst / "configure-check.json", {**identity, "cmake_flags": args, "frontend_llvm": fingerprints, "frontend_llvm_root": str(dev),
                                                  "cmake_found_llvm": found[-1], "python": str(python), "z3_lib": z3 + "/lib",
                                                  "configure_seconds": seconds, "built": False,
                                                  "mirror_source": "rsync of the checked source without .git (same layout as the archived build)"})
        print(f"TileLang 的 CMake 配置通过（只配置，没有编译）：{dst}（{seconds} 秒）；CMake 使用的前端 LLVM：{found[-1]}")
        return
    invoke("cmake", "--build", cmake, "--target", "tilelang", "tilelang_cython_wrapper", "--parallel", str(jobs), env=env, log=dst / "build.log")
    seconds = round(time.monotonic() - started)
    runtime = mirror / "build"                  # 开发布局：tilelang/env.py 到 <源码>/build/{lib,tvm} 找运行库
    runtime.mkdir(exist_ok=False)
    for name in ("lib", "tvm"):
        (runtime / name).symlink_to(cmake / name, target_is_directory=True)
    products = {p.name: sha(p) for p in sorted((cmake / "lib").glob("*.so"))}
    if not {"libtilelang.so", "libtvm.so", "libtvm_ffi.so"} <= products.keys() or not any(n.startswith("tilelang_cython_wrapper") for n in products):
        raise ValueError("没有生成所需的 TileLang、TVM 和 Cython 运行库")
    write_json(dst / "identity.json", {**identity, "cmake_flags": args, "frontend_llvm": fingerprints, "frontend_llvm_root": str(dev),
                                       "cmake_found_llvm": found[-1],
                                       "products_sha256": products, "python": str(python), "z3_lib": z3 + "/lib", "jobs": jobs, "build_seconds": seconds,
                                       "mirror_source": "rsync of the checked source without .git (same layout as the archived build)"})
    print(f"TileLang 构建完成：{dst}（{seconds} 秒）")


def buddy_flags(backend, dev, flatc, prefix):
    args = ["-DCMAKE_BUILD_TYPE=Release", "-DLLVM_ENABLE_ASSERTIONS=ON", f"-DLLVM_DIR={dev}/lib/cmake/llvm", f"-DMLIR_DIR={dev}/lib/cmake/mlir",
            "-DBUDDY_ENABLE_TESTS=OFF", "-DBUDDY_MLIR_ENABLE_PYTHON_PACKAGES=OFF", "-DBUDDY_PACKAGE_VERSION=0.1.11", "-DCMAKE_BUILD_WITH_INSTALL_RPATH=ON",
            "-DCMAKE_INSTALL_RPATH=$ORIGIN/../lib", f"-DFLATC_EXECUTABLE={flatc}", f"-DCMAKE_INSTALL_PREFIX={prefix}"]
    if backend == "fp":
        args += ["-DCMAKE_JOB_POOLS=link=1", "-DCMAKE_JOB_POOL_LINK=link"]   # 只限制同时进行的链接数，不改变产物内容
    return args


def buddy_hashes(backend):
    lock = VERSIONS["buddy"][backend]
    return {"buddy-opt": lock["buddy-opt_sha256"], "buddy-translate": VERSIONS["buddy"]["both_buddy_translate_sha256"],
            "buddy-llc": VERSIONS["buddy"]["both_buddy_llc_sha256"]}


def check_buddy_source(backend, source):
    lock = VERSIONS["buddy"][backend]
    if head(source) != lock["commit"] or git(source, "status", "--porcelain=v1", "--untracked-files=normal"):
        raise ValueError(f"Buddy {backend} 的源码必须是干净的 {lock['commit']}")
    if git(source, "ls-tree", "HEAD", "--", "llvm").split()[2] != lock["llvm_gitlink"]:
        raise ValueError(f"Buddy {backend} 的 llvm gitlink 与记录不一致")


def new_buddy_prefix(backend):
    prefix = buddy_prefix(backend)
    if prefix.exists() or not prefix.is_relative_to(work_root()):
        raise ValueError("Buddy 安装目录必须在 AME_WORK_ROOT 下且尚未存在")
    return prefix


def build_buddy(backend, jobs):
    """从固定提交的源码构建。需要 AME_FLATC；本轮发布验证没有走这条路径，见 README。"""
    source = env_path(f"AME_BUDDY_{backend.upper()}_SRC").resolve(strict=True)
    check_buddy_source(backend, source)
    dev, fingerprints = llvm("buddy_ztt")
    flatc = env_path("AME_FLATC").resolve(strict=True)
    if invoke(flatc, "--version", capture=True) != "flatc version 2.0.8":
        raise ValueError("已归档的配方使用 flatc 2.0.8")
    prefix = new_buddy_prefix(backend)
    cmake = new_dir(work_root() / f"buddy-{backend}") / "cmake"
    args = buddy_flags(backend, dev, flatc, prefix)
    invoke("cmake", "-G", "Ninja", "-S", source, "-B", cmake, *args)
    invoke("cmake", "--build", cmake, "--target", *TOOLS, "--parallel", str(jobs))
    (prefix / "bin").mkdir(parents=True, exist_ok=False)
    for name in TOOLS:
        shutil.copy2(cmake / "bin" / name, prefix / "bin" / name)
    finish_buddy(backend, prefix, dev, fingerprints, args, "built from the pinned source by this script", jobs)


def register_buddy(backend, tools_dir):
    """不重新构建：把已有的三个工具复制到工作目录，逐个核对与归档相同的 SHA256 后登记。"""
    origin = Path(tools_dir).resolve(strict=True)
    expected = buddy_hashes(backend)
    for name in TOOLS:
        if sha(origin / name) != expected[name]:
            raise ValueError(f"{origin / name} 与归档的 Buddy {backend}（{VERSIONS['buddy'][backend]['commit'][:8]}）不是同一份二进制")
    dev, fingerprints = llvm("buddy_ztt")
    prefix = new_buddy_prefix(backend)
    (prefix / "bin").mkdir(parents=True, exist_ok=False)
    for name in TOOLS:
        shutil.copy2(origin / name, prefix / "bin" / name)
    finish_buddy(backend, prefix, dev, fingerprints, None, "prebuilt tools copied from an existing installation; every hash equals the archived value; not rebuilt here", None)


def finish_buddy(backend, prefix, dev, fingerprints, args, origin, jobs):
    write_json(prefix / "identity.json", {"commit": VERSIONS["buddy"][backend]["commit"], "llvm_gitlink": VERSIONS["buddy"][backend]["llvm_gitlink"],
                                          "actual_llvm": fingerprints, "actual_llvm_root": str(dev), "cmake_flags": args, "origin": origin, "jobs": jobs,
                                          "products_sha256": {n: sha(prefix / "bin" / n) for n in TOOLS}})
    print(f"Buddy {backend} 已就绪：{prefix}")


def doctor():
    """只读地报告源码、依赖和工具链状态，不构建。"""
    source = tilelang_source()
    identity = check_tilelang(source)
    print(f"TileLang 源码 {source}\n  提交 {identity['commit']}\n  依赖 " + "，".join(f"{k}={v}" for k, v in identity["submodules"].items()))
    for role in ("frontend_mlir", "buddy_ztt"):
        prefix, samples = llvm(role)
        print(f"LLVM {role}: {prefix}（{len(samples)} 个文件的指纹和构建 targets 与归档一致）")
    for backend in ("old", "fp"):
        try:
            prefix = buddy_prefix(backend)
            record = json.loads((prefix / "identity.json").read_text())
            bad = [n for n in TOOLS if sha(prefix / "bin" / n) != record["products_sha256"][n]]
            print(f"Buddy {backend}: {prefix}（{record['origin']}；工具哈希{'一致' if not bad else '不一致：' + str(bad)}）")
        except (OSError, ValueError, KeyError) as error:
            print(f"Buddy {backend}: 尚未就绪（{error}）")
    linker = os.environ.get("AME_LD_LLD")
    if linker:
        digest = sha(Path(linker).expanduser())
        print(f"链接器 {linker}：{'与归档一致' if digest == VERSIONS['llvm']['guest_linker']['sha256'] else '与归档不同'}")
    else:
        print("链接器：未设置 AME_LD_LLD（只能编译到目标文件和反汇编）")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="action", required=True)
    for name in ("frontend", "buddy"):
        p = subs.add_parser(name)
        p.add_argument("--jobs", type=int, default=2)
        if name == "buddy":
            p.add_argument("backend", choices=("old", "fp"))
        else:
            p.add_argument("--configure-only", action="store_true",
                           help="只运行 CMake 配置并核对它找到的前端 LLVM，不编译（结果写到 configure-check.json）")
    p = subs.add_parser("register-buddy", help="登记已有的 Buddy 工具（核对哈希后复制到工作目录，不重新构建）")
    p.add_argument("backend", choices=("old", "fp"))
    p.add_argument("tools_dir", help="含有 buddy-opt、buddy-translate、buddy-llc 的 bin 目录")
    inspect = subs.add_parser("inspect-llvm", help="仅探测工具版本与锁定的样本哈希；不构建")
    inspect.add_argument("role", choices=("frontend_mlir", "buddy_ztt"))
    subs.add_parser("doctor", help="只读报告源码、依赖和工具链状态")
    args = parser.parse_args()
    if args.action == "inspect-llvm":
        prefix, fingerprints = llvm(args.role)
        print(f"{args.role}: {prefix}（{len(fingerprints)} 个文件的指纹和构建 targets 与归档一致）")
    elif args.action == "doctor":
        doctor()
    elif args.action == "register-buddy":
        register_buddy(args.backend, args.tools_dir)
    elif args.jobs < 1:
        parser.error("--jobs 必须是正数")
    elif args.action == "frontend":
        build_frontend(args.jobs, args.configure_only)
    else:
        build_buddy(args.backend, args.jobs)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        cli_error(exc)
