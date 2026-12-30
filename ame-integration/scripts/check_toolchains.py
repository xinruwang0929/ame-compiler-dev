#!/usr/bin/env python3
"""只读检查当前环境里的工具链，不构建、不下载（只有用 --json 指定文件时写一份报告）。

  check_toolchains.py [--json 文件或 -] [--strict]

检查三件事：
  1. AME_FRONTEND_LLVM、AME_ZTT_LLVM、AME_LD_LLD 是否指向锁定的工具链（样本文件指纹、版本、构建 targets、
     Ztt 指令能否汇编），以及两套 LLVM 是否确实是不同的目录；
  2. 各编译阶段在本仓库脚本里使用的工具和路径，逐项列出当前环境下的实际位置与版本；
  3. 有没有交叉污染：PATH、CMAKE_PREFIX_PATH、LLVM_DIR、MLIR_DIR、LD_LIBRARY_PATH、PYTHONPATH、
     TILELANG_RISCV_LLVM_ROOT 等里出现属于工具链的条目。

退出码：0 没有 FAIL；1 有 FAIL；加了 --strict 时有 WARN 也返回 1。
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

from common import VERSIONS, buddy_prefix, cli_error, frontend_python, lock_problems, llvm, sha, work_root

FRONTEND, ZTT = "frontend_mlir", "buddy_ztt"
KEY_TOOLS = ("llvm-config", "clang", "clang++", "ld.lld", "lld", "llc", "opt", "mlir-opt", "mlir-translate", "llvm-mc",
             "llvm-objdump", "llvm-readelf", "llvm-as", "llvm-dis", "buddy-opt", "buddy-translate", "buddy-llc")
ZTT_SAMPLE = "msettyp m0, t5\n"


class Report:
    def __init__(self):
        self.items = []
        self.roots = {}                  # 路径属于哪一套工具链，判断“串用”时用

    def add(self, check, status, detail):
        self.items.append({"check": check, "status": status, "detail": detail})

    def owner(self, path):
        for role, root in self.roots.items():
            try:
                if Path(path).resolve().is_relative_to(root):
                    return "Ztt LLVM" if role == ZTT else "前端 LLVM"
            except OSError:
                pass
        return None


def command_output(*args, input=None):
    try:
        return subprocess.run([os.fspath(a) for a in args], capture_output=True, text=True, errors="replace", timeout=120, input=input)
    except (OSError, subprocess.SubprocessError) as error:
        return subprocess.CompletedProcess(args, 1, "", str(error))


def version_line(path):
    done = command_output(path, "--version")
    return (done.stdout or done.stderr).strip().splitlines()[0] if (done.stdout or done.stderr).strip() else "(没有版本输出)"


def checks(report):
    problems = lock_problems()
    report.add("lock", "fail" if problems else "pass", "toolchains.lock.json 与 versions.yaml 的共有字段不一致：" + "；".join(problems)
               if problems else "toolchains.lock.json 与 versions.yaml 的共有字段一致")

    # 1. 两套 LLVM 的身份
    for role in (FRONTEND, ZTT):
        try:
            prefix, samples = llvm(role)
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            report.add(role, "fail", str(error))
            continue
        report.roots[role] = prefix
        report.add(role, "pass", f"{prefix}：{len(samples)} 个样本文件的 SHA256、llvm-config 的版本和构建 targets 与归档一致")
        done = command_output(prefix / "bin/llvm-mc", "-triple=riscv64", "-mattr=+m,+a,+f,+d,+c,+xame,+xame-gem5", "-filetype=obj",
                              input=ZTT_SAMPLE)
        if role == ZTT:
            report.add("ztt_xame", "pass" if done.returncode == 0 else "fail",
                       "Ztt 指令可以汇编（llvm-mc -mattr=+xame,+xame-gem5）" if done.returncode == 0
                       else "Ztt 指令不能汇编，buddy-llc 也无法生成 Ztt 指令：" + done.stderr.strip()[:200])
        else:
            report.add("frontend_xame", "info", "不含 XAME（Ztt）支持，这是预期：它只在构建 TileLang 时提供头文件和静态库"
                       if done.returncode != 0 else "意外地能汇编 Ztt 指令：它可能不是 release/v0.1.0 那套")
    if FRONTEND in report.roots and ZTT in report.roots:
        front, ztt = report.roots[FRONTEND], report.roots[ZTT]
        same = front == ztt or front.is_relative_to(ztt) or ztt.is_relative_to(front)
        report.add("separate", "fail" if same else "pass", "两套 LLVM 指向了同一个目录或互相包含" if same
                   else "前端 LLVM 与 Ztt LLVM 是两个互不包含的目录（版本号都是 24.0.0git，但不是同一套工具）")

    # 2. guest 链接器
    lock = VERSIONS["llvm"]["guest_linker"]
    linker = None
    value = os.environ.get(lock["env"])
    if not value:
        report.add("guest_linker", "warn", f"没有设置 {lock['env']}：只能编译到目标文件和反汇编，不能链接 ELF")
    else:
        linker = Path(value).expanduser()
        if not linker.is_file():
            report.add("guest_linker", "warn", f"{lock['env']}={value} 不是文件")
        else:
            digest, owner = sha(linker), report.owner(linker)
            if digest == lock["sha256"]:
                report.add("guest_linker", "pass", f"{linker}：SHA256 与归档的 LLD 21.0.0 相同")
            else:
                note = "；它在 Ztt LLVM 包里，那是 LLD 24.0.0，不是归档使用的链接器" if owner == "Ztt LLVM" else ""
                report.add("guest_linker", "warn", f"{linker}：{version_line(linker)}，SHA256 {digest[:16]}… 与归档的 LLD 21.0.0 不同{note}")

    # 3. 交叉污染
    for entry in dict.fromkeys(os.environ.get("PATH", "").split(os.pathsep)):
        folder = Path(entry or os.curdir)
        found = [tool for tool in KEY_TOOLS if (folder / tool).is_file()]
        if found:
            owner = report.owner(folder)
            versions = "，".join(f"{tool} {version_line(folder / tool)}" for tool in ("clang", "ld.lld", "llvm-config") if tool in found)
            report.add("path", "warn", f"PATH 里的 {folder} 含 {', '.join(found)}" + (f"（属于{owner}）" if owner else "")
                       + (f"；{versions}" if versions else "") + "。本仓库的脚本按绝对路径调用工具，但 TileLang 的工具查找在找不到时会退回 PATH")
    for name in ("LLVM_DIR", "MLIR_DIR", "Clang_DIR"):
        if os.environ.get(name):
            owner = report.owner(os.environ[name])
            report.add("cmake", "warn", f"{name}={os.environ[name]}" + (f"（属于{owner}）" if owner else "")
                       + "：本仓库的构建脚本会显式指定并覆盖它；手工运行 cmake 时会直接用到，前后端的构建不能共用同一个值")
    for name in ("CMAKE_PREFIX_PATH", "CMAKE_PROGRAM_PATH"):
        owned = [entry for entry in os.environ.get(name, "").split(os.pathsep) if entry and report.owner(entry)]
        if owned:
            report.add("cmake", "warn", f"{name} 里有属于工具链的条目：{'、'.join(owned)}；find_package 可能找到与 -D 指定不同的那一个")
    if os.environ.get("CMAKE_TOOLCHAIN_FILE"):
        report.add("cmake", "warn", f"设置了 CMAKE_TOOLCHAIN_FILE={os.environ['CMAKE_TOOLCHAIN_FILE']}：归档的构建没有用工具链文件")
    library = [entry for entry in os.environ.get("LD_LIBRARY_PATH", "").split(os.pathsep) if entry]
    owned = [entry for entry in library if report.owner(entry)]
    ldd = [entry for entry in library if any(Path(entry).expanduser().glob(pattern) for pattern in ("libLLVM*.so*", "libMLIR*.so*"))]
    if owned or ldd:
        report.add("runtime", "warn", f"LD_LIBRARY_PATH 里有属于工具链或含有 LLVM/MLIR 动态库的条目：{'、'.join(dict.fromkeys(owned + ldd))}；"
                   "两套包都是静态构建，不需要这些条目，留着可能让进程加载另一套的动态库")
    if os.environ.get("LD_PRELOAD"):
        report.add("runtime", "warn", f"设置了 LD_PRELOAD={os.environ['LD_PRELOAD']}")
    pythonpath = [entry for entry in os.environ.get("PYTHONPATH", "").split(os.pathsep) if entry]
    owned = [entry for entry in pythonpath if report.owner(entry)]
    if owned:
        report.add("python", "warn", f"PYTHONPATH 里有属于工具链的条目：{'、'.join(owned)}；会把那一套的 MLIR Python 绑定带进前端进程")
    if os.environ.get("AME_PYTHON"):
        # 只定位 mlir 模块，不执行它；namespace 包没有 origin，改用它的搜索路径。
        done = command_output(frontend_python(), "-s", "-B", "-c",
                              "import importlib.util as u\ns = u.find_spec('mlir')\n"
                              "print(s.origin or ';'.join(s.submodule_search_locations or []) if s else '')")
        origin = done.stdout.strip().splitlines()[-1] if done.returncode == 0 and done.stdout.strip() else ""
        if origin:
            owner = report.owner(origin)
            report.add("python", "warn" if owner else "info", f"前端解释器按当前 PYTHONPATH 会导入 {origin}" + (f"（属于{owner}）" if owner else "")
                       + "；compile.py 运行导出时会换成自己的 PYTHONPATH")

    # TileLang 自己的环境变量：构建时 CMake 的第二个候选来源，导出时运行期的第一个候选来源
    for name in ("TILELANG_RISCV_LLVM_ROOT", "TILELANG_LLVM_INSTALL_DIR"):
        if os.environ.get(name):
            owner = report.owner(os.environ[name])
            report.add("tilelang_env", "info" if owner == "Ztt LLVM" else "warn", f"{name}={os.environ[name]}" + (f"（属于{owner}）" if owner else "")
                       + ("，与 AME_ZTT_LLVM 相同" if owner == "Ztt LLVM" else
                          "；不是 AME_ZTT_LLVM。导出阶段会从它找 mlir-translate、llc、clang；构建 TileLang 时若漏传 -DTILELANG_RISCV_LLVM_ROOT，CMake 会改用它"))
    if os.environ.get("TILELANG_RISCV_BUDDY_ROOT"):
        report.add("tilelang_env", "info", f"TILELANG_RISCV_BUDDY_ROOT={os.environ['TILELANG_RISCV_BUDDY_ROOT']}；compile.py 运行导出时会覆盖为本次用的 Buddy 前缀")
    if os.environ.get("TILELANG_RISCV_OPT"):
        report.add("tilelang_env", "warn", f"设置了 TILELANG_RISCV_OPT={os.environ['TILELANG_RISCV_OPT']}：TileLang 导出会改用别的优化器")
    for name in ("CC", "CXX"):
        if os.environ.get(name):
            owner = report.owner(os.environ[name])
            if owner:
                report.add("compilers", "warn", f"{name}={os.environ[name]}（属于{owner}）：归档的前端构建用的是系统的 gcc / g++")
    return linker


def stages(report, linker):
    """各编译阶段在本仓库脚本里使用的工具链，以及当前环境下的实际位置。"""
    rows = []

    def row(stage, variable, path, tool=None):
        path = Path(path) if path else None
        target = path / "bin" / tool if path and tool else path
        state = "(未设置)" if not target else version_line(target) if target.is_file() else "尚未就绪"
        rows.append({"stage": stage, "variable": variable, "path": str(path) if path else None, "state": state})
    front = report.roots.get(FRONTEND)
    ztt = report.roots.get(ZTT)
    row("TileLang 构建：LLVM/MLIR 头文件与静态库", "AME_FRONTEND_LLVM", front, "llvm-config")
    row("TileLang 导出：Python 与构建出的 TileLang/TVM 运行库", "AME_PYTHON", os.environ.get("AME_PYTHON"), None)
    for backend in ("old", "fp"):
        row(f"后端 {backend}：buddy-opt、buddy-translate、buddy-llc", f"AME_BUDDY_{backend.upper()}_PREFIX", buddy_prefix(backend), "buddy-opt")
    row("驱动编译与汇编：clang、llvm-mc", "AME_ZTT_LLVM", ztt, "clang")
    row("反汇编：llvm-objdump", "AME_ZTT_LLVM", ztt, "llvm-objdump")
    rows.append({"stage": "链接 ELF：ld.lld", "variable": "AME_LD_LLD", "path": str(linker) if linker else None,
                 "state": version_line(linker) if linker and linker.is_file() else "(未设置)" if not linker else "不是文件"})
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--json", help="把检查结果写成 JSON（文件路径，或 - 表示标准输出）")
    parser.add_argument("--strict", action="store_true", help="有 WARN 时也返回非零退出码")
    args = parser.parse_args()
    report = Report()
    linker = checks(report)
    table = stages(report, linker)
    counts = {status: sum(item["status"] == status for item in report.items) for status in ("pass", "info", "warn", "fail")}
    ok = not counts["fail"] and not (args.strict and counts["warn"])      # --strict 时 WARN 也算不通过
    result = {"ok": ok, "strict": args.strict, "counts": counts, "checks": report.items, "stages": table,
              "work_root": str(work_root())}
    if args.json != "-":                    # JSON 写文件时仍打印可读的摘要；只有 JSON 直接输出时才不打印
        marks = {"pass": "PASS", "info": "INFO", "warn": "WARN", "fail": "FAIL"}
        print("工具链检查（只读）")
        for item in report.items:
            print(f"[{marks[item['status']]}] {item['check']}: {item['detail']}")
        print("\n各编译阶段使用的工具链：")
        for item in table:
            print(f"  {item['stage']}\n      {item['variable']} = {item['path'] or '(未设置)'}  [{item['state']}]")
        counts = result["counts"]
        print(f"\n结论：{'通过' if ok else '未通过'}；FAIL {counts['fail']}，WARN {counts['warn']}，INFO {counts['info']}，PASS {counts['pass']}"
              + ("（--strict：WARN 也算不通过）" if args.strict else ""))
    if args.json:
        text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.json == "-":
            sys.stdout.write(text)
        else:
            Path(args.json).write_text(text, encoding="utf-8")
    if not ok:
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        cli_error(exc)
