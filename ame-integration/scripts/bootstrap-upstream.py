#!/usr/bin/env python3
"""方案 B：从公开上游取得固定基线的 TileLang-RISCV，再依次应用 TL-001/002/003 补丁，恢复出实验所用的前端源码。

    python3 -B ame-integration/scripts/bootstrap-upstream.py --dest <新目录> [--upstream <地址>] [--submodules]

做了什么：
  1. 克隆上游（默认 https://github.com/RuyiAI-Stack/tilelang-riscv.git），检出到基线提交并核对 tree 哈希；
  2. 逐个核对三个补丁的 SHA-256，用 git am 按顺序应用（--keep-non-patch 保留标题里的 “[TL-00x] ”）。补丁保留原始的作者、日期和完整提交说明，
     提交者身份和提交时间取自版本清单，所以得到的三个提交与原始提交的哈希**完全相同**；
  3. 核对每一步的 tree 哈希，最后建立 baseline/original、feature/wxr-tl001-003 分支和
     baseline-original、tl001、tl002、tl003 标签；
  4. --submodules：再检出构建所需的 TVM、TileKernels 两个子模块（含 TVM 的嵌套依赖）并核对提交。

其它选项：
  --no-commit      只用 git apply 改工作树、核对 tree 哈希，不产生提交、分支和标签；
  --own-identity    用本机 git 配置的身份作为提交者（提交哈希会是新的，只核对 tree 哈希）。
目标目录必须是新目录；本脚本不修改任何已有仓库。克隆需要能访问上游（或 --upstream 指向的镜像）。
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import subprocess

import build
from common import INTEGRATION, REPO, VERSIONS, cli_error, invoke, sha, work_root

UPSTREAM = "https://github.com/RuyiAI-Stack/tilelang-riscv.git"
STEPS = (("TL-001", "tl001"), ("TL-002", "tl002"), ("TL-003", "tl003"))


def plain_git(env, *args):
    return invoke("git", *args, env=env, capture=True)


def tree_of_worktree(dest, env):
    """工作树（含已跟踪文件的改动和新增的未忽略文件）对应的 tree 哈希。只用临时索引，不动真实索引，不产生提交。"""
    tmp = dest / ".git" / "ame-verify-index"
    local = dict(env, GIT_INDEX_FILE=str(tmp))
    try:
        plain_git(local, "-C", str(dest), "read-tree", "HEAD")
        plain_git(local, "-C", str(dest), "add", "-A", "--", ".")
        return plain_git(local, "-C", str(dest), "write-tree")
    finally:
        tmp.unlink(missing_ok=True)


def fetch_upstream(args, dest, env):
    lock = VERSIONS["tilelang"]
    print(f"从 {args.upstream} 取得基线 {lock['baseline']}（需要网络或可访问的本地镜像）")
    invoke("git", "clone", "--no-checkout", "--no-hardlinks", "--single-branch", "--branch", "main", "--", args.upstream, str(dest), env=env)
    invoke("git", "-C", str(dest), "checkout", "--detach", lock["baseline"], env=env)
    if plain_git(env, "-C", str(dest), "rev-parse", "HEAD") != lock["baseline"] or \
            plain_git(env, "-C", str(dest), "rev-parse", "HEAD^{tree}") != lock["baseline_tree"]:
        raise ValueError("检出结果的提交或 tree 哈希与锁定的原始基线不一致")


def apply_patches(args, dest, env):
    lock = VERSIONS["tilelang"]
    exact = not args.no_commit and not args.own_identity
    if exact:
        env.update(GIT_COMMITTER_NAME=lock["commit_identity"]["name"], GIT_COMMITTER_EMAIL=lock["commit_identity"]["email"])
    made = {}
    for name, _ in STEPS:
        key = name.lower().replace("-", "")
        patch = INTEGRATION / "patches" / f"{name}.patch"
        if sha(patch) != lock["patches"][name]["sha256"]:
            raise ValueError(f"{patch.name} 的内容与版本清单记录的不同")
        if args.no_commit:
            plain_git(env, "-C", str(dest), "apply", "--check", str(patch))
            plain_git(env, "-C", str(dest), "apply", str(patch))
            actual = tree_of_worktree(dest, env)
        else:
            invoke("git", "-C", str(dest), "am", "--keep-non-patch", "--committer-date-is-author-date", str(patch), env=env)
            made[name] = plain_git(env, "-C", str(dest), "rev-parse", "HEAD")
            if exact and made[name] != lock[key]:
                raise ValueError(f"{name} 应用后的提交哈希 {made[name]} 与原始提交 {lock[key]} 不同")
            actual = plain_git(env, "-C", str(dest), "rev-parse", "HEAD^{tree}")
        if actual != lock[key + "_tree"]:
            raise ValueError(f"{name} 之后的 tree 哈希与归档不一致：{actual}")
    return made


def add_refs(made, env, dest):
    lock = VERSIONS["tilelang"]
    plain_git(env, "-C", str(dest), "branch", "baseline/original", lock["baseline"])
    plain_git(env, "-C", str(dest), "branch", "-f", "feature/wxr-tl001-003", "HEAD")
    plain_git(env, "-C", str(dest), "tag", "baseline-original", lock["baseline"])
    for name, tag in STEPS:
        plain_git(env, "-C", str(dest), "tag", tag, made[name])


def init_submodules(dest, env):
    """检出构建前端所需的两个子模块（会联网），并核对它们与嵌套子模块都在固定提交上。"""
    for path in ("3rdparty/tvm", "3rdparty/TileKernels"):
        invoke("git", "-C", str(dest), "submodule", "update", "--init", "--", path, env=env)
    invoke("git", "-C", str(dest / "3rdparty/tvm"), "submodule", "update", "--init", "--recursive", env=env)
    for path in ("3rdparty/tvm", "3rdparty/TileKernels"):
        print(f"  {path}: {build.dependency_state(dest, path, VERSIONS['tilelang']['submodules'][path])}")


def run(args):
    dest = args.dest.expanduser().absolute()
    if dest.exists():
        raise ValueError(f"目标目录已存在，不会覆盖：{dest}")
    if dest.resolve().is_relative_to(REPO) and not dest.resolve().is_relative_to(work_root()):
        raise ValueError("目标目录不要放在本发布仓库里（除非在 AME_WORK_ROOT 下）。")
    dest.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    env.pop("GIT_INDEX_FILE", None)
    fetch_upstream(args, dest, env)
    made = apply_patches(args, dest, env)
    if args.no_commit:
        print(f"已应用三个补丁（未提交）：工作树的 tree 哈希与归档 TL-003 相同（{VERSIONS['tilelang']['tl003_tree']}）")
    else:
        add_refs(made, env, dest)
        print(f"源码已恢复到 {dest}：tree {VERSIONS['tilelang']['tl003_tree']}，与归档 TL-003 相同。")
        for name, tag in STEPS:
            same = "与原始提交相同" if made[name] == VERSIONS["tilelang"][name.lower().replace("-", "")] else "新的哈希"
            print(f"  {tag:8s} {made[name]}  {same}")
        print("已建立分支 baseline/original、feature/wxr-tl001-003 和标签 baseline-original、tl001、tl002、tl003。")
    if args.submodules:
        init_submodules(dest, env)
    print(f'后续：export AME_TILELANG_SRC="{dest}"' + ("" if args.submodules else "，并按 README 取得 3rdparty/tvm、3rdparty/TileKernels 两个子模块"))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--dest", required=True, type=Path, help="尚不存在的目标目录")
    parser.add_argument("--upstream", default=UPSTREAM, help="上游仓库地址，或可本地访问的镜像 / 克隆")
    parser.add_argument("--no-commit", action="store_true", help="只应用补丁、核对 tree，不产生提交、分支和标签")
    parser.add_argument("--own-identity", action="store_true", help="用本机 git 配置的身份作为提交者（提交哈希是新的）")
    parser.add_argument("--submodules", action="store_true", help="同时检出 TVM、TileKernels 子模块（需要联网）")
    args = parser.parse_args()
    if args.own_identity and args.no_commit:
        parser.error("--own-identity 只用于默认的提交模式")
    if args.upstream != UPSTREAM and not args.upstream.startswith(("https://", "git://", "ssh://")) and not os.path.exists(args.upstream):
        parser.error("--upstream 既不是 URL 也不是存在的本地路径")
    run(args)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        cli_error(exc)
