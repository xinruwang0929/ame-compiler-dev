"""发布副本的路径、版本和只读工具检查。不会自动下载依赖。"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shlex
import stat
import subprocess

INTEGRATION = Path(__file__).resolve().parents[1]
REPO = INTEGRATION.parent
VERSIONS = json.loads((INTEGRATION / "versions.yaml").read_text(encoding="utf-8"))


def work_root() -> Path:
    return Path(os.environ.get("AME_WORK_ROOT", REPO / ".ame-work")).expanduser().resolve()


def env_path(var: str, default=None) -> Path:
    value = os.environ.get(var) or default
    if value is None:
        raise ValueError(f"请设置 {var}；不会搜索 PATH 或换用其他版本。")
    # Preserve the venv executable entry: resolving its final symlink loses the venv.
    return Path(value).expanduser().absolute()


def invoke(*args, env=None, cwd=None, capture=False, log=None):
    cmd = [os.fspath(x) for x in args]
    if capture:
        return subprocess.check_output(cmd, env=env, cwd=cwd, text=True).strip()
    print("+", shlex.join(cmd), flush=True)
    if log is None:
        subprocess.run(cmd, env=env, cwd=cwd, check=True)
    else:
        with Path(log).open("wb") as stream:  # 完整输出留在工作目录的日志里
            subprocess.run(cmd, env=env, cwd=cwd, check=True, stdout=stream, stderr=subprocess.STDOUT)


def git(repo, *args):
    local = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1", GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0")
    return invoke("git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", repo, *args, env=local, capture=True)


def head(repo):
    if Path(git(repo, "rev-parse", "--show-toplevel")) != repo.resolve():
        raise ValueError(f"没有独立检出依赖或源码：{repo}")
    return git(repo, "rev-parse", "HEAD")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def write_json(path, record):
    with path.open("x", encoding="utf-8") as stream:
        json.dump(record, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")


def content_digest(root):
    """普通目录的内容指纹（不含 .git、__pycache__、*.pyc）：按相对路径排序的“模式 摘要 路径”。

    用于没有做 git 检出、而是从别处复制来的依赖源码：只能证明它与记录这份指纹时的内容逐字节相同，
    不能证明它与某个 Git 提交的对应关系；那种对应关系要靠 git 检出（HEAD == 固定提交）来证明。
    """
    rows = []
    for directory, subdirs, names in os.walk(root):
        subdirs[:] = sorted(name for name in subdirs if name not in (".git", "__pycache__"))
        for name in sorted(names):
            if name.endswith((".pyc", ".pyo")):
                continue
            path = Path(directory) / name
            status = path.lstat()
            relative = path.relative_to(root).as_posix()
            if stat.S_ISLNK(status.st_mode):
                rows.append((relative, "120000", "link:" + os.readlink(path)))
            elif stat.S_ISREG(status.st_mode):
                rows.append((relative, "100755" if status.st_mode & 0o111 else "100644", sha(path)))
    rows.sort()
    digest = hashlib.sha256()
    for relative, mode, value in rows:
        digest.update(f"{mode} {value} {relative}\n".encode())
    return len(rows), digest.hexdigest()


def new_dir(path):
    if not path.resolve().is_relative_to(work_root()):
        raise ValueError("构建、输入生成及输出目录必须放在 AME_WORK_ROOT 下。")
    if path.resolve() == work_root() or path.resolve() == REPO:
        raise ValueError("请指定一个新的子目录，不要将工作根或仓库根作为输出。")
    path.mkdir(parents=True, exist_ok=False)
    return path


def llvm(role):
    lock = VERSIONS["llvm"][role]
    prefix = env_path(lock["env"]).resolve(strict=True)
    samples = {}
    for rel, expected in lock["sha256"].items():
        path = prefix / rel
        observed = sha(path)
        if observed != expected:
            raise ValueError(f"{role} 指纹不同：{rel}；不能用同名 LLVM 版本替代。实际 SHA256={observed}")
        samples[rel] = observed
    tool = prefix / "bin/llvm-config"
    if invoke(tool, "--version", capture=True) != lock["version"]:
        raise ValueError(f"{role} 的 llvm-config 版本不匹配")
    if Path(invoke(tool, "--prefix", capture=True)).resolve() != prefix:
        raise ValueError(f"{role} 的 llvm-config --prefix 与指定安装根不一致")
    if invoke(tool, "--targets-built", capture=True).split() != lock["config"]["targets"]:
        raise ValueError(f"{role} 的构建 targets 不匹配")
    return prefix, samples


def link_tool(allow_different=False):
    lock = VERSIONS["llvm"]["guest_linker"]
    path = env_path(lock["env"]).resolve(strict=True)
    digest = sha(path)
    if digest != lock["sha256"] and not allow_different:
        raise ValueError("链接器与归档 LLD 21.0.0 不同。只做静态编译可不链接；尝试其他链接器需显式 --allow-different-linker，结果不可与归档直接比性能。")
    return path, digest


def frontend_python():
    return env_path("AME_PYTHON").absolute()


def frontend_build():
    return env_path("AME_FRONTEND_BUILD", work_root() / "frontend").resolve()


def buddy_prefix(backend):
    return env_path(f"AME_BUDDY_{backend.upper()}_PREFIX", work_root() / f"buddy-{backend}" / "prefix").resolve()


def cli_error(error):
    raise SystemExit(f"失败：{error}") from None
