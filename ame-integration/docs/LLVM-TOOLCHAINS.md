# LLVM 工具链：安装、核对与分工

按**发布包和 SHA-256** 选工具链，不按 `llvm-config --version`。两套 LLVM 都显示 `24.0.0git`，但来源、目标、库和指令支持都不同，必须分开管理。本仓库不分发任何安装包，脚本只从官方 Release 下载并校验。

| 环境变量 | 用途 | 取得哪一份 |
|---|---|---|
| `AME_FRONTEND_LLVM` | 只在构建 TileLang-RISCV 时用：CMake 的 `find_package(LLVM/MLIR)` 取它的头文件、静态库和配置 | Buddy-MLIR [release/v0.1.0](https://github.com/buddy-compiler/buddy-mlir/releases/tag/release/v0.1.0) 的 LLVM 包 |
| `AME_ZTT_LLVM` | 构建新旧两版 Buddy；后端流程里的 `clang`、`llvm-mc`、`llvm-objdump` | Buddy-MLIR [release/v0.1.11](https://github.com/buddy-compiler/buddy-mlir/releases/tag/release/v0.1.11) 的 LLVM 包，带 Ztt v0.6 的 `xame`、`xame-gem5` |
| `AME_LD_LLD` | 可选，只在链接 guest ELF 时用；指向一个可执行文件 | [OpenXiangShan/AME_llvm@22c930a6](https://github.com/OpenXiangShan/AME_llvm/tree/22c930a6825636cfeb0c3db676d3cf8b57375cfa) 的预编译 LLD 21.0.0，不是 v0.1.11 包里的 LLD 24 |

官方地址、大小、SHA-256、发布提交和验证状态在 [toolchains.lock.json](../toolchains.lock.json)，归档所用文件的样本指纹在 [versions.yaml](../versions.yaml)，实测记录在 [VALIDATION.md](VALIDATION.md) 第 11 节。

**验证范围（2026-12-30）**：前端包从官方地址实际下载并解压；两个包解压后都与归档所用的安装逐文件一致；TileLang 的 CMake 配置能识别新解压的前端目录；两套包都通过了最小的 C++ 编译链接测试。后端包本轮用已有的官方压缩包安装，没有重新下载；第 4 节取得 LLD 的命令没有重新执行；从源码重建 LLVM 或 LLD、在全新机器上从零安装并完整编译，都**没有验证**。逐项状态见 toolchains.lock.json 的 `verification`。

## 1. 安装两个 LLVM 开发包

在仓库根目录执行。目标是 Ubuntu 24.04 x86_64，需要 Python 3.12、curl、CA 证书和系统 `libzstd1`（不需要 Python 的 zstd 包）。两个包的压缩文件和解压目录合计约 13.1 GiB，建议预留 15 GiB 以上。安装位置必须是新目录，脚本不覆盖已有安装；已有安装时跳过前两条，直接做第 2 节的核对。

```bash
export AME_FRONTEND_LLVM="$HOME/toolchains/tilelang-mlir-0.1.0"
export AME_ZTT_LLVM="$HOME/toolchains/buddy-ztt-llvm-0.1.11"
python3 -I ame-integration/scripts/fetch_llvm.py install frontend_mlir --install "$AME_FRONTEND_LLVM"
python3 -I ame-integration/scripts/fetch_llvm.py install buddy_ztt --install "$AME_ZTT_LLVM"
python3 -B ame-integration/scripts/check_toolchains.py
```

| 用途 | 官方资产 | 字节数 | SHA-256（与 GitHub Release API 的 `digest` 相同） |
|---|---|---:|---|
| 前端 | [llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.gz](https://github.com/buddy-compiler/buddy-mlir/releases/download/release/v0.1.0/llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.gz) | 1,609,674,670 | `fe7a9f3dde466decbfa50fc8f89494dcfc401b31826f8a8b513562aa37edaabd` |
| 后端 | [llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.zst](https://github.com/buddy-compiler/buddy-mlir/releases/download/release/v0.1.11/llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.zst) | 954,208,238 | `1fe28f9b7286e37b972e804916f705705a5f0a329c10036bab21fd7cbde76657` |

- 压缩包缓存在 `~/.cache/ame-toolchains`（`--cache <目录>` 可改）。缓存里的包和已有的压缩包（`--archive <文件>`）都先核对大小和 SHA-256 再使用。
- 下载中断后重新执行同一条命令，从 `.part` 文件续传。只走 HTTPS，证书校验保持开启，脚本也不读取用户的 curlrc。需要代理时只在当前命令的环境里设置 `HTTPS_PROXY`，不要改全局配置。
- 元数据可以独立核对：[v0.1.0](https://api.github.com/repos/buddy-compiler/buddy-mlir/releases/tags/release/v0.1.0)、[v0.1.11](https://api.github.com/repos/buddy-compiler/buddy-mlir/releases/tags/release/v0.1.11)。在 `assets` 里选 x86_64 的 `llvm-` 文件；RISC-V 主机包、`buddy-` 工具包和 Python wheel 都不是这里要的开发包。
- 安装时先解压到同一文件系统上的临时目录，核对条目数量、`llvm-config` 的版本、安装根、目标列表和样本文件指纹，通过后才改名为目标目录。
- 不要把两个安装的 `bin`、`lib` 或安装根放进全局的 `PATH`、`CMAKE_PREFIX_PATH`、`LD_LIBRARY_PATH`，也不要给两个构建共用 `LLVM_DIR`、`MLIR_DIR`。

## 2. 核对已有安装

`verify` 和 `build.py inspect-llvm` 是快速检查：`llvm-config` 的版本、安装根、目标列表，以及 versions.yaml 里 9 个（前端）或 11 个（后端）样本文件的 SHA-256。它们只能证明抽样的文件相同。

`compare` 是完整比对：对每个普通文件计算 SHA-256，对每个符号链接比较目标，列出缺失、额外、类型不同、内容不同、链接指向不同和可执行位不同的条目；修改时间只报告。前端的空文件 `.extracted-ok` 是旧安装流程留下的标记，单独列出。任何差异都使退出码非零。

```bash
python3 -I ame-integration/scripts/fetch_llvm.py verify frontend_mlir --prefix "$AME_FRONTEND_LLVM"
python3 -I ame-integration/scripts/fetch_llvm.py verify buddy_ztt --prefix "$AME_ZTT_LLVM"

# --archive：先核对官方压缩包，再直接流式读取它与已有目录比较，不用再解压一份
python3 -I ame-integration/scripts/fetch_llvm.py compare frontend_mlir \
  --archive "$HOME/.cache/ame-toolchains/llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.gz" \
  --existing "$AME_FRONTEND_LLVM"
python3 -I ame-integration/scripts/fetch_llvm.py compare buddy_ztt \
  --archive "$HOME/.cache/ame-toolchains/llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.zst" \
  --existing "$AME_ZTT_LLVM"
```

`--official <目录>` 可以代替 `--archive`，与另一份解压目录比较；`--report <文件>` 把完整清单写成 JSON，文件要放在安装目录之外。两个目录互相相同本身不能证明来源，要证明来源请用 `--archive`。

## 3. 两套包的来源与差异

| | 前端 | 后端 |
|---|---|---|
| Buddy 发布 | release/v0.1.0，2026-10-15 | release/v0.1.11，2026-12-07 |
| 发布提交 | `2860a0e135966387e22c48e61105c99a824ef7fe` | `a10fd4d4be34a49c89d5cbf52f158c7284cbac0d` |
| 发布提交记录的 `llvm` 子模块指针 | `3845a20590afedfbece4d000f97a6cfbbea3bf43` | `163d6a753b583aa6b216cd54da198e2769d249c6` |
| `llvm-config --targets-built` | `RISCV X86` | `RISCV NVPTX AMDGPU X86` |
| 发布脚本的 `LLVM_ENABLE_PROJECTS` | `mlir;clang` | `mlir;clang;lld` |
| `LLVMConfig.cmake` 导出的构建配置 | Release，assertions、EH、RTTI 关闭，静态 | 相同 |
| `bin` 条目 / `lib` 顶层的 `.a` | 152 / 619 | 161 / 685 |
| MLIR Python 绑定 | 包内有 `python_packages/mlir_core` | 发布脚本打包时删除了 `python_packages`；`python-packages` 里是 lit，不是绑定 |
| XAME（`xame`、`xame-gem5`） | 不识别 | 识别，可汇编、反汇编 Ztt v0.6 指令 |
| 解压后大小 | 5,303,629,334 字节 | 6,166,697,209 字节 |

两个包里 `include/llvm/Support/VCSRevision.h` 的 `LLVM_REVISION`、`LLVM_REPOSITORY` 都没有定义。子模块指针是发布仓库的记录，不是从二进制里读出来的；精确复现以资产的 SHA-256 为准。发布脚本的参数记录在 toolchains.lock.json 的 `recorded_build_recipe`，本项目没有按它重建过 LLVM。

**两版 Buddy 共用后端包。** 旧版 Buddy 的子模块指针就是 `163d6a75…`；新版 `5081aad1e32ed9f5ebf96f30565b73f3c4c4eecb` 的指针是 `b6987179e57e3421f3d916ac6303cc691255c129`，多一个 BDLAME 提交（27 个文件，涉及 IR、RISC-V 后端、文档和测试，不含 `mlir/`）。实验中两版都用 release/v0.1.11 的包构建，两版的 `buddy-llc`、`buddy-translate` 逐字节相同。不要初始化新版 Buddy 的 `llvm` 子模块来替代它。Buddy 自己的 `LLVM_ENABLE_ASSERTIONS=ON` 作用于 Buddy 的代码，不会重编 LLVM。

**Ztt v0.6 来自后端包。** 它是 RuyiAI-Stack/llvm-project 的 XAME 扩展：[指令定义](https://github.com/RuyiAI-Stack/llvm-project/blob/163d6a753b583aa6b216cd54da198e2769d249c6/llvm/lib/Target/RISCV/RISCVInstrInfoXAME.td)、[状态处理](https://github.com/RuyiAI-Stack/llvm-project/blob/163d6a753b583aa6b216cd54da198e2769d249c6/llvm/lib/Target/RISCV/RISCVXAMEState.cpp)。安装目录里的 `include/llvm/IR/IntrinsicsRISCVXAME.td` 定义 `llvm.riscv.ztt.*`，`include/llvm/Support/RISCVXAME.h` 定义 gem5 用的配置（4×4、32 个 M 寄存器、4 个 ACC 寄存器）。两版 Buddy 都没有 `patches/llvm`，使用官方包不需要另打补丁。

前端包不能代替后端包：它不认识 `+xame`、`+xame-gem5`，对 `msettyp`、`mls.rm` 等指令报 `unrecognized instruction mnemonic`。反过来用后端包构建前端是否得到相同输出没有验证。

## 4. 可选：取得 guest 链接器 LLD 21

AME_gem5 的提交 `6677b2c8f6e76363050427009d47c5481f9e53bf` 把 `toolchain/AME_llvm` 指向 OpenXiangShan/AME_llvm 的 `22c930a6825636cfeb0c3db676d3cf8b57375cfa`（分支 `ztt-v0.6-dev`）。这个提交没有 LLVM 源码，只有预编译包的两个分片和校验和。下面的命令按该提交的内容取得同一个包，在新目录里解压，不需要构建或运行 gem5。命令是根据公开仓库的内容整理的，本轮没有重新执行；本机使用的安装已按同样的校验和核对过。不要对已有安装运行上游的 `build_toolchain.sh`，它会先删除 `toolchain/install`。

```bash
export AME_LD_LLD="$HOME/toolchains/ame-guest-ld/bin/ld.lld"
(
  set -eu
  dest=${AME_LD_LLD%/bin/ld.lld}
  work=$(mktemp -d)
  git clone --single-branch --branch ztt-v0.6-dev https://github.com/OpenXiangShan/AME_llvm.git "$work/AME_llvm"
  cd "$work/AME_llvm"                                  # 当前就是 22c930a6…，用 git rev-parse HEAD 核对
  cat ame_toolchain.tar.gz.part000 ame_toolchain.tar.gz.part001 > ame_toolchain.tar.gz
  sha256sum -c ame_toolchain.sha256                    # 三项都应是 OK
  mkdir -p "$(dirname "$dest")" && mkdir "$dest"
  tar -xzf ame_toolchain.tar.gz -C "$dest"
  printf '%s  %s\n' 1defc0681850f72285dc0b0cca2c79ccc694d43a9494999adc27a7877617be16 "$AME_LD_LLD" | sha256sum -c -
  "$AME_LD_LLD" --version                              # LLD 21.0.0 (compatible with GNU linkers)
)
python3 -B ame-integration/scripts/check_toolchains.py --strict
```

合并后的 `ame_toolchain.tar.gz` 是 116,680,812 字节，SHA-256 `b789a3addd548e3820d94704f21193f64a6ce8a0d8496bc9f075181a37cf9882`。这份 LLD 的 LLVM 源码提交没有确定：预编译包不含源码，`clang --version` 只报 `21.0.0git`。AME_llvm 的另一个分支 `ztt-v0.6`（`21f8826a…`）发布的是针对上游 LLVM `b010a18d…` 的 3 个补丁，时间比预编译包晚；它是不是这份二进制的源码、能否重建出相同的 LLD，都没有验证。只编译到目标文件和反汇编时不需要链接器。

## 5. 检查环境，并确认各阶段用的是哪一套

```bash
python3 -B ame-integration/scripts/check_toolchains.py           # FAIL 时退出码 1
python3 -B ame-integration/scripts/check_toolchains.py --strict  # WARN 也算失败
python3 -B ame-integration/scripts/build.py inspect-llvm frontend_mlir
python3 -B ame-integration/scripts/build.py inspect-llvm buddy_ztt
```

`check_toolchains.py` 做三件事：核对 `AME_FRONTEND_LLVM`、`AME_ZTT_LLVM`、`AME_LD_LLD`（指纹、版本、目标列表、后端能否汇编一条 Ztt 指令、两套 LLVM 是否为不同的目录）；列出各编译阶段在当前环境里实际会用的路径和版本；检查 `PATH`、`CMAKE_PREFIX_PATH`、`LLVM_DIR`、`MLIR_DIR`、`LD_LIBRARY_PATH`、`PYTHONPATH`、`TILELANG_RISCV_LLVM_ROOT`、`CC` 等变量里有没有混入工具链。它只检查环境和文件，不代表已经完成构建。

| 编译阶段 | 用到的工具链 | 由谁指定 |
|---|---|---|
| 构建 TileLang | `AME_FRONTEND_LLVM` 的头文件和静态库；归档的 651 个目标文件里只有 `src/target/codegen_riscv.cc.o` 依赖它 | `build.py frontend` 传给 CMake 的 `TILELANG_RISCV_LLVM_ROOT` |
| 导出算子（`export_tilelang.py`） | Python 和上一步构建出的 TileLang、TVM 运行库，不加载任何 LLVM 动态库 | `AME_PYTHON`、`AME_FRONTEND_BUILD` |
| `buddy-opt`、`buddy-translate`、`buddy-llc` | 登记的 Buddy 工具，构建时静态链接了后端包 | `AME_BUDDY_*_PREFIX` |
| 驱动编译、汇编、反汇编 | `clang`、`llvm-mc`、`llvm-objdump` | `AME_ZTT_LLVM` |
| 链接 guest ELF | `ld.lld` | `AME_LD_LLD` |

导出时 `compile.py` 给子进程设置的 `TILELANG_RISCV_LLVM_ROOT` 是后端工具根，供 TileLang 自己查找外部工具；它与构建时传给 CMake 的前端包不是同一个值。设置好 `AME_TILELANG_SRC`、`AME_PYTHON` 之后，可以单独确认新取得的 LLVM 能被 TileLang 的构建识别，结果写到 `AME_WORK_ROOT` 下的一个新目录：

```bash
AME_FRONTEND_BUILD="$AME_WORK_ROOT/frontend-config-check" \
  python3 -B ame-integration/scripts/build.py frontend --configure-only
```

它只运行 CMake 配置，并核对配置日志里的 LLVM 就是 `AME_FRONTEND_LLVM`，不编译。其余依赖和完整的构建、编译步骤见[集成指南](../README.md)。
