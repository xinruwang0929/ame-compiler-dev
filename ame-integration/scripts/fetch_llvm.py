#!/usr/bin/env python3
"""取得锁定的 LLVM 工具链：从官方 Release 下载（可续传）、校验、安装到新目录、与已有安装逐文件比较。

  fetch_llvm.py fetch   ROLE [--archive 压缩包] [--cache 目录]
  fetch_llvm.py install ROLE --install 新目录 [--archive 压缩包] [--cache 目录]
  fetch_llvm.py verify  ROLE --prefix 目录
  fetch_llvm.py compare ROLE --official 官方解压目录 --existing 已有安装目录 [--report 文件]
  fetch_llvm.py compare ROLE --archive 官方压缩包   --existing 已有安装目录 [--report 文件]
  fetch_llvm.py scan    ROLE --archive 压缩包        （维护用：输出压缩包的条目统计，供更新锁定文件）

ROLE：frontend_mlir（TileLang 构建期使用的 LLVM/MLIR）或 buddy_ztt（Buddy 与 Ztt 指令使用的 LLVM）。
压缩包的名称、大小和 SHA256 取自 ../toolchains.lock.json，身份指纹（版本、构建 targets、样本文件）取自
../versions.yaml；两个文件共有的字段会交叉核对。

脚本只新建目录，不修改、不覆盖任何已有安装；不往仓库里写文件；不含本机路径。
下载只走 HTTPS 并保持证书校验；需要代理时在当前会话设置环境变量 HTTPS_PROXY。
需要 Python 3.12+；.tar.zst 用系统自带的 libzstd 解压，不依赖其他 Python 包。
"""
from __future__ import annotations

import argparse
import collections
import ctypes
import ctypes.util
import hashlib
import json
import os
from pathlib import Path
import shlex
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time

INTEGRATION = Path(__file__).resolve().parents[1]
LOCK = INTEGRATION / "toolchains.lock.json"
VERSIONS = INTEGRATION / "versions.yaml"
MARGIN = 256 * 1024 * 1024      # 除压缩包声明的解压大小之外要求的磁盘余量
ATTEMPTS = 8                    # 单次下载最多的续传次数
# 证书相关的退出码不重试，也不允许关闭校验：出错时检查系统 CA 证书或代理，不要给 curl 加 --insecure。
CURL_FATAL = {22: "HTTP 错误（资源不存在或无权访问）", 33: "服务器不支持断点续传", 51: "证书或密钥不符",
              60: "服务器证书校验失败", 77: "CA 证书有问题", 78: "远程资源不存在"}


class Failure(Exception):
    pass


def run(*args):
    return subprocess.check_output([os.fspath(a) for a in args], text=True, stderr=subprocess.STDOUT).strip()


def sha256_file(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def gib(value):
    return f"{value / 2**30:.2f} GiB"


def load(role):
    """读出这个角色的锁定条目和归档的身份指纹；两个文件共有的字段不一致时拒绝继续。"""
    entry = json.loads(LOCK.read_text(encoding="utf-8"))["roles"][role]
    identity = json.loads(VERSIONS.read_text(encoding="utf-8"))["llvm"][role]
    asset = entry["asset"]
    for key, value in (("env", entry["env"]), ("version", entry["version"]),
                       ("source_url", entry["official"]["llvm_repo"]), ("source_commit", entry["official"]["llvm_commit"]),
                       ("release_asset_url", asset["url"]), ("release_asset_size", asset["size"]),
                       ("release_asset_sha256", asset["sha256"])):
        if value != identity[key]:
            raise Failure(f"toolchains.lock.json 与 versions.yaml 的 {role}.{key} 不一致，请先修正")
    if asset["github_api_digest"] != "sha256:" + asset["sha256"] or not asset["url"].endswith("/" + asset["name"]):
        raise Failure(f"锁定文件里 {role} 的资产名称、地址或摘要互相不一致")
    return entry, identity


# ---------------------------------------------------------------- 下载与校验

def need_free(folder, amount, purpose):
    free = shutil.disk_usage(folder).free
    if free < amount + MARGIN:
        raise Failure(f"{purpose} 需要 {gib(amount)} 加 {gib(MARGIN)} 余量，{folder} 所在文件系统只剩 {gib(free)}")


def verify_archive(path, asset):
    size = path.stat().st_size
    if size != asset["size"]:
        raise Failure(f"压缩包大小不符：{path.name} 实际 {size} 字节，锁定 {asset['size']} 字节")
    actual = sha256_file(path)
    if actual != asset["sha256"]:
        raise Failure(f"压缩包 SHA256 不符：{path.name} 实际 {actual}，锁定 {asset['sha256']}")
    return actual


def download(dest, asset):
    """下载到 dest；已有残片 dest.part 时从断点续传。完成后校验大小和 SHA256，再改名为 dest。"""
    if shutil.which("curl") is None:
        raise Failure("需要 curl")
    part = dest.with_name(dest.name + ".part")
    if part.exists() and part.stat().st_size > asset["size"]:
        part.unlink()                      # 比锁定的压缩包还大，只能是错误响应留下的内容
    for attempt in range(1, ATTEMPTS + 1):
        done = part.stat().st_size if part.exists() else 0
        if done == asset["size"]:
            break                          # 字节已经下齐（上次在续传中断后退出），直接进入校验
        need_free(dest.parent, asset["size"] - done, "下载")
        print(f"下载（第 {attempt}/{ATTEMPTS} 次，从 {done} 字节处续传）：{asset['url']}", flush=True)
        # -q 必须放在第一位：不读用户的 curlrc，避免其中的设置关闭证书校验或改写协议限制。
        code = subprocess.run(["curl", "-q", "-fL", "--proto", "=https", "--proto-redir", "=https", "-C", "-",
                               "--connect-timeout", "30", "--speed-limit", "1024", "--speed-time", "60",
                               "--retry", "3", "--output", str(part), asset["url"]]).returncode
        if code == 0:
            break
        if code in CURL_FATAL:
            raise Failure(f"curl 退出码 {code}：{CURL_FATAL[code]}")
        print(f"  curl 退出码 {code}，{min(5 * attempt, 30)} 秒后续传", flush=True)
        time.sleep(min(5 * attempt, 30))
    else:
        if not part.exists() or part.stat().st_size != asset["size"]:
            raise Failure(f"续传 {ATTEMPTS} 次后仍未下载完成；残片保留在 {part}，重新运行会继续")
    try:
        verify_archive(part, asset)
    except Failure:
        part.unlink()
        raise Failure("下载内容与锁定的大小或 SHA256 不符，已删除残片；请重新运行") from None
    part.rename(dest)
    return dest


def fetch_archive(args, entry):
    asset = entry["asset"]
    if args.archive:
        archive = Path(args.archive).expanduser().resolve(strict=True)
        verify_archive(archive, asset)
        print(f"压缩包大小和 SHA256 与锁定值一致：{archive}")
        return archive
    cache = (args.cache or Path.home() / ".cache" / "ame-toolchains").expanduser()
    cache.mkdir(parents=True, exist_ok=True)
    dest = cache / asset["name"]
    if dest.exists():
        verify_archive(dest, asset)
        print(f"复用已下载并校验的压缩包：{dest}")
        return dest
    return download(dest, asset)


# ---------------------------------------------------------------- 解压

class _ZstdBuffer(ctypes.Structure):
    _fields_ = [("pointer", ctypes.c_void_p), ("size", ctypes.c_size_t), ("position", ctypes.c_size_t)]


class ZstdReader:
    """zstd 流式解压的只读文件对象（只实现 read），直接调用系统的 libzstd。"""

    def __init__(self, raw):
        self.raw, self.out, self.out_pos, self.finished, self.stream = raw, b"", 0, False, None
        self.pending = self.offset = None
        names = [name for name in ("libzstd.so.1", "libzstd.so", ctypes.util.find_library("zstd")) if name]
        for index, name in enumerate(names):
            try:
                self.lib = ctypes.CDLL(name)
                break
            except OSError:
                if index == len(names) - 1:
                    raise Failure("找不到 libzstd（Ubuntu/Debian 上它属于 libzstd1 包）") from None
        lib = self.lib
        lib.ZSTD_createDStream.restype, lib.ZSTD_createDStream.argtypes = ctypes.c_void_p, []
        for name in ("ZSTD_initDStream", "ZSTD_decompressStream", "ZSTD_isError", "ZSTD_DStreamInSize",
                     "ZSTD_DStreamOutSize", "ZSTD_freeDStream"):
            getattr(lib, name).restype = ctypes.c_size_t
        lib.ZSTD_decompressStream.argtypes = [ctypes.c_void_p, ctypes.POINTER(_ZstdBuffer), ctypes.POINTER(_ZstdBuffer)]
        lib.ZSTD_initDStream.argtypes = lib.ZSTD_freeDStream.argtypes = [ctypes.c_void_p]
        lib.ZSTD_getErrorName.restype, lib.ZSTD_getErrorName.argtypes = ctypes.c_char_p, [ctypes.c_size_t]
        self.stream = lib.ZSTD_createDStream()
        if not self.stream:
            raise MemoryError("ZSTD_createDStream")
        code = lib.ZSTD_initDStream(self.stream)
        if lib.ZSTD_isError(code):
            raise Failure(f"libzstd 初始化失败：{lib.ZSTD_getErrorName(code).decode()}")
        self.source = ctypes.create_string_buffer(lib.ZSTD_DStreamInSize())
        self.target = ctypes.create_string_buffer(max(lib.ZSTD_DStreamOutSize(), 1 << 20))

    def _decompress(self):
        if self.pending is not None and self.offset >= len(self.pending):
            self.pending = None
        if self.pending is None:
            block = self.raw.read(len(self.source))
            if not block:
                if self.finished:
                    return
                raise Failure("zstd 数据在帧结束前中断：压缩包不完整")
            self.source[:len(block)] = block
            self.pending, self.offset = memoryview(self.source)[:len(block)], 0
        target = _ZstdBuffer(ctypes.addressof(self.target), len(self.target), 0)
        source = _ZstdBuffer(ctypes.addressof(self.source) + self.offset, len(self.pending) - self.offset, 0)
        code = self.lib.ZSTD_decompressStream(self.stream, ctypes.byref(target), ctypes.byref(source))
        if self.lib.ZSTD_isError(code):
            raise Failure(f"zstd 解压失败：{self.lib.ZSTD_getErrorName(code).decode()}")
        self.offset += source.position        # position 是相对本次传入的起始地址的，要累加成块内偏移
        self.out, self.out_pos = self.target.raw[:target.position], 0
        self.finished = code == 0

    def read(self, size):
        pieces, count = [], 0
        while count < size:
            if self.out_pos < len(self.out):
                end = min(self.out_pos + size - count, len(self.out))
                pieces.append(self.out[self.out_pos:end])
                count, self.out_pos = count + end - self.out_pos, end
            elif not self.finished:
                self._decompress()
            else:
                break
        return b"".join(pieces)

    def close(self):
        if getattr(self, "stream", None):
            self.lib.ZSTD_freeDStream(self.stream)
            self.stream = None


def open_tar(archive, compression):
    if compression == "gzip":
        return tarfile.open(archive, "r|gz", bufsize=1 << 20)
    if compression == "zstd":
        return tarfile.open(fileobj=ZstdReader(open(archive, "rb")), mode="r|", bufsize=1 << 20)
    raise Failure(f"不支持的压缩格式：{compression}")


def safe_name(name):
    parts = [part for part in name.replace("\\", "/").split("/") if part not in ("", ".")]
    if name.startswith(("/", "\\")) or ".." in parts or (not parts and name not in (".", "./")):
        raise Failure(f"压缩包里有不安全的路径：{name!r}")
    return "/".join(parts) or "."


def extract(archive, root, asset):
    """流式解压到已存在的空目录 root，同时核对条目数量。"""
    need_free(root.parent, asset["uncompressed_bytes"], "解压")
    counts, total = collections.Counter(), 0
    started = time.monotonic()
    with open_tar(archive, asset["compression"]) as tar:
        for member in tar:
            safe_name(member.name)
            kind = "dir" if member.isdir() else "symlink" if member.issym() else "file" if member.isreg() else "other"
            if kind == "other":
                raise Failure(f"压缩包里有不支持的条目类型：{member.name}（{member.type!r}）")
            tar.extract(member, root, filter="data")
            counts[kind] += 1
            total += member.size
    for kind in ("file", "symlink"):
        if counts[kind] != asset["entries"][kind]:
            raise Failure(f"解压出的 {kind} 有 {counts[kind]} 个，锁定文件记录的是 {asset['entries'][kind]} 个")
    print(f"解压完成：{counts['file']} 个文件、{counts['symlink']} 个符号链接、{gib(total)}，用时 {time.monotonic() - started:.0f} 秒")
    return counts


# ---------------------------------------------------------------- 身份检查

def verify_prefix(prefix, role, entry, identity):
    """目录应当满足的身份条件：必需文件、llvm-config 的版本和构建 targets、与归档相同的样本文件指纹。"""
    prefix = Path(prefix).expanduser().resolve(strict=True)
    problems = [f"缺少 {rel}" for rel in entry["required_files"] if not (prefix / rel).is_file()]
    report = {"role": role, "prefix": str(prefix), "problems": problems}
    config = prefix / "bin/llvm-config"
    if config.is_file():
        version = run(config, "--version")
        targets = run(config, "--targets-built").split()
        reported = Path(run(config, "--prefix")).resolve()
        report.update(llvm_config_version=version, targets=targets, llvm_config_prefix=str(reported))
        if version != entry["version"]:
            problems.append(f"llvm-config --version 是 {version}，锁定 {entry['version']}")
        if targets != identity["config"]["targets"]:
            problems.append(f"llvm-config --targets-built 是 {';'.join(targets)}，锁定 {';'.join(identity['config']['targets'])}")
        if reported != prefix:
            problems.append(f"llvm-config --prefix 报告 {reported}，与目录 {prefix} 不一致（安装树不能重定位）")
    for rel, expected in identity["sha256"].items():
        path = prefix / rel
        observed = sha256_file(path) if path.is_file() else None
        if observed != expected:
            problems.append(f"{rel} 与归档指纹不同：实际 {observed}，归档 {expected}")
    report["fingerprint_files"] = len(identity["sha256"])
    return report


# ---------------------------------------------------------------- 清单与比较

def record(digest, size, executable, mtime):
    return (digest, size, executable, mtime)


def inventory_tree(root):
    files, links, others, dirs = {}, {}, {}, set()

    def fail(error):
        raise error
    for base, subdirs, names in os.walk(root, onerror=fail):
        for name in subdirs + names:
            path = Path(base) / name
            rel = path.relative_to(root).as_posix()
            status = path.lstat()
            if stat.S_ISLNK(status.st_mode):
                links[rel] = os.readlink(path)
            elif stat.S_ISDIR(status.st_mode):
                dirs.add(rel)
            elif stat.S_ISREG(status.st_mode):
                files[rel] = record(sha256_file(path), status.st_size, bool(status.st_mode & 0o111), int(status.st_mtime))
            else:
                others[rel] = oct(status.st_mode)
    return {"files": files, "links": links, "others": others, "dirs": dirs}


def inventory_archive(archive, asset):
    files, links, others, dirs, total = {}, {}, {}, set(), 0
    with open_tar(archive, asset["compression"]) as tar:
        for member in tar:
            rel = safe_name(member.name)
            if member.isdir():
                dirs.add(rel)
            elif member.issym():
                links[rel] = member.linkname
            elif member.isreg():
                with tar.extractfile(member) as stream:
                    files[rel] = record(hashlib.file_digest(stream, "sha256").hexdigest(), member.size,
                                        bool(member.mode & 0o111), int(member.mtime))
                total += member.size
            else:
                others[rel] = repr(member.type)
    return {"files": files, "links": links, "others": others, "dirs": dirs, "uncompressed_bytes": total}


def counts_of(inv):
    return {key: len(value) for key, value in inv.items() if isinstance(value, (dict, list))}


def kind_of(inv, rel):
    return "file" if rel in inv["files"] else "link" if rel in inv["links"] else "other" if rel in inv["others"] else None


def compare(official, existing, ignore):
    """已有的 side 里 ignore 列出的本地标记单独列出，不参与判定。"""
    existing = {"files": dict(existing["files"]), "links": dict(existing["links"]), "others": dict(existing["others"]),
                "dirs": existing["dirs"]}
    ignored = {}
    for name in ignore:
        if name in existing["files"]:
            ignored[name] = existing["files"].pop(name)
        elif name in existing["links"]:
            ignored[name] = existing["links"].pop(name)
    result = {"ignored_local_markers": ignored, "identical": 0, "missing": [], "extra": [], "content_different": [],
              "link_target_different": [], "type_mismatch": [], "exec_bit_different": [], "mtime_different": []}
    for rel in sorted(set().union(*(set(inv[key]) for inv in (official, existing) for key in ("files", "links", "others")))):
        if rel == ".":
            continue
        left, right = kind_of(official, rel), kind_of(existing, rel)
        if left is None:
            result["extra"].append(rel)
        elif right is None:
            result["missing"].append(rel)
        elif left != right:
            result["type_mismatch"].append({"path": rel, "official": left, "existing": right})
        elif left == "file":
            new, old = official["files"][rel], existing["files"][rel]
            if new[0] != old[0]:
                result["content_different"].append({"path": rel, "official_sha256": new[0], "existing_sha256": old[0],
                                                    "official_size": new[1], "existing_size": old[1]})
                continue
            if new[2] != old[2]:
                result["exec_bit_different"].append(rel)
            if new[3] != old[3]:
                result["mtime_different"].append(rel)
            result["identical"] += 1
        elif left == "link":
            if official["links"][rel] != existing["links"][rel]:
                result["link_target_different"].append({"path": rel, "official": official["links"][rel], "existing": existing["links"][rel]})
            else:
                result["identical"] += 1
    result["dirs_only_official"] = sorted(official["dirs"] - existing["dirs"] - {"."})
    result["dirs_only_existing"] = sorted(existing["dirs"] - official["dirs"] - {"."})
    return result


def by_top(paths):
    counter = collections.Counter(path["path"].split("/")[0] if "/" in path["path"] else "(根目录)"
                                  for path in map((lambda item: item if isinstance(item, dict) else {"path": item}), paths))
    return "，".join(f"{name} {number}" for name, number in sorted(counter.items())) or "无"


def print_comparison(result, label, existing_root):
    print(f"官方：{label}\n已有：{existing_root}")
    print(f"  逐项相同 {result['identical']}；内容不同 {len(result['content_different'])}；符号链接指向不同 {len(result['link_target_different'])}；"
          f"类型不同 {len(result['type_mismatch'])}；缺失 {len(result['missing'])}；额外 {len(result['extra'])}；"
          f"可执行位不同 {len(result['exec_bit_different'])}；修改时间不同 {len(result['mtime_different'])}")
    for key, title in (("missing", "缺失"), ("extra", "额外"), ("content_different", "内容不同"), ("type_mismatch", "类型不同")):
        if result[key]:
            print(f"  {title}按顶层目录：{by_top(result[key])}")
    markers = "，".join(f"{name}（{info[1]} 字节，SHA256 {info[0][:16]}…）" if not isinstance(info, str) else name
                        for name, info in result["ignored_local_markers"].items())
    print(f"  单独列出的本地标记 {len(result['ignored_local_markers'])}：{markers or '无'}")
    if result["dirs_only_official"] or result["dirs_only_existing"]:
        print(f"  只在一侧存在的目录：官方 {result['dirs_only_official'][:10]}；已有 {result['dirs_only_existing'][:10]}")


def differs(result):
    return bool(result["missing"] or result["extra"] or result["content_different"] or result["link_target_different"]
                or result["type_mismatch"] or result["exec_bit_different"])


# ---------------------------------------------------------------- 子命令

def cmd_fetch(args):
    entry, _ = load(args.role)
    print(f"压缩包就绪：{fetch_archive(args, entry)}")


def cmd_install(args):
    entry, identity = load(args.role)
    install = Path(args.install).expanduser().absolute()
    if os.path.lexists(install):
        raise Failure(f"--install 必须是尚不存在的新目录（不会覆盖已有目录）：{install}")
    archive = fetch_archive(args, entry)
    install.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".fetch-llvm-", dir=install.parent))
    root = staging / "root"
    root.mkdir()
    try:
        extract(archive, root, entry["asset"])
        report = verify_prefix(root, args.role, entry, identity)
        if report["problems"]:
            raise Failure("官方包没有通过身份检查：" + "；".join(report["problems"]))
        root.rename(install)
    finally:
        shutil.rmtree(staging, ignore_errors=True)
    print(f"身份检查通过：{report['fingerprint_files']} 个样本文件的 SHA256 与归档相同；"
          f"llvm-config {report['llvm_config_version']}，targets {';'.join(report['targets'])}")
    print(f"已安装到 {install}")
    print(f"export {entry['env']}={shlex.quote(str(install))}")


def cmd_verify(args):
    entry, identity = load(args.role)
    report = verify_prefix(Path(args.prefix), args.role, entry, identity)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if report["problems"]:
        raise Failure("目录没有通过身份检查：" + "；".join(report["problems"]))
    print("通过：与锁定的工具链身份一致（样本文件指纹、版本、构建 targets）")


def cmd_compare(args):
    entry, _ = load(args.role)
    existing_root = Path(args.existing).expanduser().resolve(strict=True)
    if args.official:
        official_root = Path(args.official).expanduser().resolve(strict=True)
        if official_root == existing_root:
            raise Failure("官方目录与已有目录是同一个目录")
        official, label = inventory_tree(official_root), str(official_root)
    else:
        archive = Path(args.archive).expanduser().resolve(strict=True)
        verify_archive(archive, entry["asset"])
        print("压缩包大小和 SHA256 与锁定值一致；不落盘，直接流式读取并与已有目录比较", flush=True)
        official, label = inventory_archive(archive, entry["asset"]), f"{archive}（只读压缩包）"
    existing = inventory_tree(existing_root)
    result = compare(official, existing, args.ignore or entry["local_markers"])
    result.update(role=args.role, official=label, existing=str(existing_root),
                  counts={"official": counts_of(official), "existing": counts_of(existing)})
    if args.report:
        Path(args.report).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"完整清单已写入 {args.report}")
    print_comparison(result, label, existing_root)
    if differs(result):
        raise Failure("已有目录与官方压缩包的内容不一致；差异见上面的统计和完整清单")
    print(f"结论：{existing_root} 与官方压缩包逐文件一致（只忽略上面单独列出的本地标记）")


def cmd_scan(args):
    """维护用：量出压缩包的条目统计。压缩包先按锁定的大小和 SHA256 校验，所以更新锁定文件时先改这两项。"""
    entry, _ = load(args.role)
    archive = Path(args.archive).expanduser().resolve(strict=True)
    verify_archive(archive, entry["asset"])
    inv = inventory_archive(archive, entry["asset"])
    unsafe = sorted(rel for rel, target in inv["links"].items() if target.startswith("/") or
                    os.path.normpath(os.path.join(os.path.dirname(rel), target)).startswith(".."))
    print(json.dumps({"entries": {"file": len(inv["files"]), "symlink": len(inv["links"]), "dir": len(inv["dirs"]),
                                  "other": len(inv["others"])}, "uncompressed_bytes": inv["uncompressed_bytes"],
                      "top_level": sorted({rel.split("/")[0] for key in ("files", "links") for rel in inv[key]}),
                      "unsafe_links": unsafe}, ensure_ascii=False, indent=2))


def main():
    if sys.version_info < (3, 12):
        raise SystemExit("需要 Python 3.12 或更高版本")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    subs = parser.add_subparsers(dest="action", required=True)
    helps = {"fetch": "下载（可续传）或复用压缩包，并校验大小和 SHA256",
             "install": "下载、校验并解压到一个新目录，再做身份检查",
             "verify": "检查一个已有目录是否是锁定的工具链（只读）",
             "compare": "官方包与已有安装目录逐文件比较（只读）",
             "scan": "维护用：输出压缩包的条目统计"}
    for name, text in helps.items():
        sub = subs.add_parser(name, help=text)
        sub.add_argument("role", choices=("frontend_mlir", "buddy_ztt"))
        if name in ("fetch", "install"):
            sub.add_argument("--archive", type=Path, help="已下载的官方压缩包；省略则从官方地址下载到缓存目录")
            sub.add_argument("--cache", type=Path, help="压缩包缓存目录（默认 ~/.cache/ame-toolchains）")
        if name == "install":
            sub.add_argument("--install", type=Path, required=True, help="新的安装目录（不得已存在）")
        if name == "verify":
            sub.add_argument("--prefix", type=Path, required=True, help="要检查的工具链目录")
        if name == "compare":
            official = sub.add_mutually_exclusive_group(required=True)
            official.add_argument("--official", type=Path, help="用 install 得到的官方解压目录")
            official.add_argument("--archive", type=Path, help="官方压缩包；不落盘，直接流式比较")
            sub.add_argument("--existing", type=Path, required=True, help="已有的安装目录（只读）")
            sub.add_argument("--ignore", action="append", help="已有目录里单独列出的本地标记（可重复；默认取锁定文件的 local_markers）")
            sub.add_argument("--report", type=Path, help="把完整差异清单写成 JSON")
        if name == "scan":
            sub.add_argument("--archive", type=Path, required=True)
    args = parser.parse_args()
    {"fetch": cmd_fetch, "install": cmd_install, "verify": cmd_verify, "compare": cmd_compare, "scan": cmd_scan}[args.action](args)


if __name__ == "__main__":
    try:
        main()
    except (Failure, OSError, tarfile.TarError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"失败：{exc}") from None
