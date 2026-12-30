# ame-compiler-dev

**English.** Personal research project on the TileLang-RISCV compiler backend for the Ztt (AME) matrix extension. It publishes three frontend optimizations (TL-001, TL-002, TL-003) as Git patches on top of a pinned upstream baseline, a script that rebuilds the optimized compiler source from the public upstream repository, a recipe for compiling TileLang operators through Buddy-MLIR's floating-point AME support down to RISC-V Ztt assembly and ELF, and the archived correctness and performance results. The floating-point AME instructions are generated and numerically verified, but they are **not yet faster** than the scalar code (about 18% more cycles on the one measured case). This repository contains no compiler source itself.

本项目是个人研究工作，面向 TileLang-RISCV 的 RISC-V 后端和 Ztt（AME）矩阵扩展。中文说明如下，技术术语保留英文。

## 1. 项目简介

本项目围绕 TileLang 算子到 RISC-V Ztt（AME）指令的自动映射，目的如下：

- **TileLang RISC-V 前端优化研究**：让 TileLang 前端把更多逐元素循环表示成 Linalg，供后端映射。
- **TL-001/002/003 优化方案展示**：三次修改各有独立的提交、补丁和说明，可以分别查看。
- **Buddy-MLIR 浮点 AME 指令生成验证**：把优化后的前端接到含浮点支持的上游 Buddy-MLIR 上，确认生成并通过数值验证的 Ztt 指令。
- **不同编译器优化方案比较**：所有人在同一个原始基线上开发，用 Git 直接比较方案。
- **编译流程复现及性能测试**：给出从算子源码到 ELF 的完整命令，以及已有的 gem5 结果。

**重要结论**：浮点 AME 指令已经生成并通过 N512 数值验证，但新版 Buddy 尚未做后端优化，`pre_split_mixes` N512 的周期反而增加约 18%。本仓库不声称已经实现 AME 性能加速。

| 验证层次 | 状态 |
|---|---|
| 源码可恢复 | **已验证**：公开上游的基线加三个补丁，得到的 TL-003 与原始提交**哈希完全相同**（`07397f10…`） |
| 本机独立编译 | **已验证**：用同一份源码树独立构建前端，两个算子的各阶段产物与归档逐字节相同 |
| LLVM 工具链 | **已验证**：两套 LLVM 都是 Buddy-MLIR 官方发布的预编译包（release/v0.1.0、release/v0.1.11），重新下载、解压后与现用安装逐文件一致；guest 链接器 LLD 21.0.0 的公开来源也已核对。见 [LLVM-TOOLCHAINS.md](ame-integration/docs/LLVM-TOOLCHAINS.md) |
| 全新机器复现 | **未验证**：没有在另一台机器上从零安装全部依赖并完整编译；LLVM 和 LLD 的源码重建没有验证 |

各步骤的验证记录见 [VALIDATION.md](ame-integration/docs/VALIDATION.md)。

## 2. 编译器整体架构及工作流程

```text
官方 TileKernels 算子（Python）
  │  tilelang.lower(func, target="riscv")
  ▼
TileLang-RISCV 前端（TL-001/002/003）：TIR → 通用 MLIR（Linalg / SCF / MemRef）
  │  buddy-opt --canonicalize --cse --llvm-request-c-wrappers
  ▼
Buddy-MLIR：--lower-linalg-to-ame=target=gem5 → AME Dialect → --lower-ame → LLVM dialect
  │  buddy-translate --buddy-to-llvmir
  ▼
LLVM IR ── buddy-llc（riscv64，+m,+a,+f,+d,+c,+xame,+xame-gem5）── Ztt 汇编 / 目标文件 ── ld.lld ── ELF
```

| 层次 | 文件 | 看什么 |
|---|---|---|
| 前端输出 | `kernel.tir`、`01_lowered.tir`、`kernel.mlir` | TileLang 的 TIR 和通用 MLIR；TL-001/002/003 只影响 `kernel.mlir` |
| AME 映射 | `linalg.mlir`、`kernel.ame.mlir` | 映射前后：哪些 `linalg.generic` 变成了 `ame.*` 操作 |
| 降级 | `01_ame_lowered.mlir`、`02_llvm.mlir`、`03_kernel.ll` | AME → `llvm.riscv.ztt.*` → LLVM dialect → LLVM IR |
| 机器码 | `04_kernel.s`、`04_kernel.o`、`05_kernel.dis` | Ztt 汇编、目标文件、反汇编 |

## 3. TL-001 / TL-002 / TL-003 优化内容

三次修改都只涉及 `src/target/codegen_riscv.cc` 和对应的上游测试，是线性的三个提交。任何条件证明不了时都保持原来的代码路径。

| 版本 | 完整 Git 提交 | 优化内容（修改的函数） | 补丁 | 归档的效果 |
|---|---|---|---|---|
| 原始基线 `baseline-original` | `23984e73683976e956a75339c8a0ee0881e18d0f` | 上游 TileLang-RISCV，不含本研究的修改 | — | — |
| TL-001 `tl001` | `752adf4e889505b6ab6fc3e5504a072589d8da41` | **普通并行循环结构化识别**：没有 `BlockRealize` 的 `T.Parallel` 完美嵌套，在循环变量、写入覆盖、表达式、布局和别名都可证明时生成带 parallel 轴的 `linalg.generic`（`MatchBareParallelElementwiseNest`、`CheckElementwiseNestAccesses`） | [TL-001.patch](ame-integration/patches/TL-001.patch)（+518 / −34） | 最小 i32 用例：`linalg.generic` 0 → 1。官方算子在这一项单独实施时产物不变 |
| TL-002 `tl002` | `237be02e5216faba7ad1e067676846976509a734` | **偏移索引及标量广播识别**：常量偏移或非整块的读取生成 `memref.subview`，固定下标的读取在循环前加载一次并作为标量输入（`ClassifyIndices`、`ValidateBufferForPattern`、`TryLowerElementwiseLoopNest`） | [TL-002.patch](ame-integration/patches/TL-002.patch)（+665 / −46） | `pre_split_mixes`：`linalg.generic` 0 → 3；`pre_big_fuse`：0 → 1。宿主数值差分与原始编译器逐位相同 |
| TL-003 `tl003` | `07397f10d96685fac3f2f7b1ae95e8472b155ce1` | **共享访问分析与线程分区折叠**：统一的共享内存读写分析、if/else 阶段对齐，以及能证明“同一线程区间重复执行等价于执行一次”时每个区间只发射一次（`BufferAccessVisitor`、`AlignIfElsePhaseOffsets`、`ReplayEquivalenceAnalyzer`） | [TL-003.patch](ame-integration/patches/TL-003.patch)（+3047 / −104） | `pre_big_fuse` 的 8 个对象里两个 96 次的串行线程循环 → 0；kernel 函数静态指令 987 → 944。宿主数值逐位相同 |

这些效果来自归档的静态分析和宿主数值验证，**不是性能数字**；没有为三次修改单独运行 gem5。详细说明见 [TL-001](ame-integration/reports/TL-001/README.md)、[TL-002](ame-integration/reports/TL-002/README.md)、[TL-003](ame-integration/reports/TL-003/README.md)。

## 4. Buddy-MLIR 浮点 AME 支持

| 版本 | 完整提交 | 说明 |
|---|---|---|
| 旧版 Buddy-MLIR | `a10fd4d4be34a49c89d5cbf52f158c7284cbac0d`（`release/v0.1.11`） | `--lower-linalg-to-ame` 只认 i32；浮点的 `linalg.generic` 被还原成标量循环。本仓库只把它当作对照 |
| 新版 Buddy-MLIR | `5081aad1e32ed9f5ebf96f30565b73f3c4c4eecb` | 含上游 [PR #1149](https://github.com/buddy-compiler/buddy-mlir/pull/1149)：逐元素浮点运算、浮点 matmul、FP32 行列归约 |

两版源码都没有自主修改。TL-003 前端接新版 Buddy 后（p0 流程）：

- `pre_split_mixes` 的 comb 段（`comb = x[:, 8:24] * scale[2] + base[8:24]`）被转换成 **13 个 AME 操作**，最终是 13 条 Ztt 指令；另外两个含 `exp`、除法的段不被转换。
- `pre_big_fuse` 生成 0 条 Ztt 指令：它的循环大部分没有在前端结构化成 Linalg。
- gem5 中数值正确，但周期增加约 18%（第 11 节）。原因见 [BUDDY-RCA-001](ame-integration/reports/BUDDY-RCA-001/README.md)：每个 4×4 tile 的 11 条 Ztt 指令外面约有 1,110 条标量打包、拆包和控制指令。

## 5. 仓库目录结构

```text
ame-compiler-dev/
├── README.md                      本文件
├── LICENSE                        本人原创内容的使用许可（不是开源许可证）
├── THIRD-PARTY-NOTICES.md         第三方许可与归属
├── .gitignore
└── ame-integration/
    ├── README.md                  构建与编译的详细指南
    ├── CHANGELOG.md               集成记录
    ├── versions.yaml              全部依赖的固定提交、哈希和配置
    ├── toolchains.lock.json        两套 LLVM 和 guest 链接器的官方地址、大小、SHA-256 与验证状态
    ├── patches/                   TL-001.patch、TL-002.patch、TL-003.patch
    ├── scripts/
    │   ├── bootstrap-upstream.py  从公开上游的基线恢复优化后的 TileLang 源码
    │   ├── build.py               doctor、inspect-llvm、frontend、buddy、register-buddy
    │   ├── fetch_llvm.py          下载、校验、安装官方 LLVM 包，并与已有安装逐文件比较
    │   ├── check_toolchains.py    检查三个工具链变量和交叉污染
    │   ├── compile.py             TileLang → Linalg → AME → LLVM IR → Ztt 汇编 → ELF
    │   ├── export_tilelang.py     前端导出（记录实际加载的库）
    │   ├── ame_ops.py             Ztt v0.6 指令清单与静态统计
    │   ├── compare-runs.py        逐阶段比较两次编译输出
    │   ├── check_outputs.py       离线核对 pre_split_mixes 的输出
    │   └── common.py
    ├── inputs/                    测试输入的生成脚本、用例定义和两个 N512 用例的 manifest
    ├── kernels/                   guest 驱动、启动汇编和输出封装
    ├── examples/                  归档的 Linalg、AME Dialect 和 Ztt 汇编示例（只供阅读）
    ├── env/                       环境变量模板与 Python 依赖版本清单
    ├── reports/                   TL-001/002/003、BUDDY-001、BUDDY-002、BUDDY-RCA-001 摘要
    ├── results/                   BUDDY-002 的周期与数值结果、RCA 指标表
    └── docs/                      验证记录、LLVM 工具链说明、依赖身份、第三方材料、发布记录
```

## 6. 环境及版本依赖

| 组件 | 版本 | 获取方式 |
|---|---|---|
| 主机 | 归档实验：Ubuntu 24.04 x86_64、CPython 3.12.3、GCC 13.3.0、CMake 3.28.3、Ninja 1.11.1；另需 Git、rsync、curl、系统 libzstd（取得 LLVM 包用）、zlib 开发文件、Python 开发头文件、Cython、z3-solver | 系统包管理器 |
| TileLang-RISCV | 基线 `23984e73…` + TL-003 `07397f10…` | 第 8 节的恢复脚本（上游 https://github.com/RuyiAI-Stack/tilelang-riscv ） |
| 子模块 `3rdparty/tvm`、`3rdparty/TileKernels` | `882a7748…`、`36d9e45d…` | `git submodule update`；其余三个子模块本流程不需要 |
| Buddy-MLIR（浮点） | `5081aad1e32ed9f5ebf96f30565b73f3c4c4eecb` | https://github.com/buddy-compiler/buddy-mlir ，检出到该提交后构建 |
| Buddy-MLIR（旧版，对照） | `a10fd4d4be34a49c89d5cbf52f158c7284cbac0d` | 同上 |
| Buddy 使用的 LLVM/MLIR（新旧两版共用） | 24.0.0git；Buddy-MLIR release/v0.1.11 的 LLVM 包，带 Ztt v0.6 的 `xame`，发布记录的源码指针 `163d6a753b583aa6b216cd54da198e2769d249c6`，目标 RISCV/NVPTX/AMDGPU/X86 | [官方发布资产](https://github.com/buddy-compiler/buddy-mlir/releases/download/release/v0.1.11/llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.zst)，SHA-256 `1fe28f9b7286e37b972e804916f705705a5f0a329c10036bab21fd7cbde76657`；`fetch_llvm.py install buddy_ztt` 下载、校验并解压到新目录 |
| 前端构建使用的 LLVM/MLIR | 24.0.0git，目标 RISCV/X86；Buddy-MLIR release/v0.1.0 的 LLVM 包，发布记录的源码指针 `3845a20590afedfbece4d000f97a6cfbbea3bf43` | [官方发布资产](https://github.com/buddy-compiler/buddy-mlir/releases/download/release/v0.1.0/llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.gz)，SHA-256 `fe7a9f3dde466decbfa50fc8f89494dcfc401b31826f8a8b513562aa37edaabd`；`fetch_llvm.py install frontend_mlir` 下载、校验并解压到新目录 |
| guest 链接器（可选） | LLD 21.0.0 | [OpenXiangShan/AME_llvm@22c930a6](https://github.com/OpenXiangShan/AME_llvm/tree/22c930a6825636cfeb0c3db676d3cf8b57375cfa) 的预编译工具链，随 https://github.com/OpenXiangShan/AME_gem5 分发；不是 v0.1.11 包里的 LLD 24。只生成到目标文件时不需要 |
| Python 包 | apache-tvm-ffi 0.1.9、torch 2.9.1+cu130、NumPy 2.5.4、z3-solver 4.15.4.0、Cython 3.3.0 等 | 见 [env/](ame-integration/env/) 下的版本清单 |

**两套 LLVM 显示版本相同，但不是同一个安装**：构建目标、CMake 配置和二进制哈希都不同。不要因为都是 `24.0.0git` 就合并它们：前端包不识别 `+xame`，不能拿去做后端。安装、核对和逐项差异见 [LLVM-TOOLCHAINS.md](ame-integration/docs/LLVM-TOOLCHAINS.md)，各自的指纹和依据见 [LLVM-and-gem5.md](ame-integration/docs/LLVM-and-gem5.md)。guest 链接器是另一份预编译工具链，它的 LLVM 源码提交没有确定。新版 Buddy 源码记录的 llvm 子模块指针是 `b6987179…`，与实验实际使用的 `163d6a75…` 包不是同一个版本（相差一个 BDLAME 提交、27 个文件）；实验没有用它，新旧两版 Buddy 都链接 release/v0.1.11 的包。

## 7. Quick Start 快速开始

下面的命令都在仓库根目录执行，脚本和参数与仓库里的脚本一致。**全新机器上从第 1 步做到第 10 步还没有验证**；每一步已经验证到什么程度见本节末尾的表。

```bash
# 1. 克隆公开仓库（HTTPS，不需要 GitHub 账号）
git clone https://github.com/xinruwang0929/ame-compiler-dev.git
cd ame-compiler-dev

# 准备：环境变量和 Python 环境
cp ame-integration/env/local.env.example ame-integration/env/local.env   # local.env 被 Git 忽略；按本机情况改路径
source ame-integration/env/local.env        # 至少核对 AME_PYTHON、AME_FRONTEND_LLVM、AME_ZTT_LLVM、AME_TILELANG_SRC
python3.12 -m venv "$AME_WORK_ROOT/venv"    # AME_PYTHON 指向这个解释器；需要系统的 python3-venv
"$AME_PYTHON" -m pip install -r ame-integration/env/requirements-runtime.txt   # torch 的 cu130 版本需要你自己的包源，见清单里的注释

# 2 和 3. 从公开上游恢复基线并应用 TL-001/002/003 补丁，同时检出两个必需的子模块
python3 -B ame-integration/scripts/bootstrap-upstream.py --dest "$AME_TILELANG_SRC" --submodules
git -C "$AME_TILELANG_SRC" rev-parse tl003    # 07397f10d96685fac3f2f7b1ae95e8472b155ce1

# 4 和 5. 两套 LLVM：从 Buddy-MLIR 官方 Release 下载、校验 SHA-256 并解压到新目录
# （压缩文件加解压目录共约 13 GiB；两个包分工不同，不能互相替代，见第 6 节）
python3 -I ame-integration/scripts/fetch_llvm.py install frontend_mlir --install "$AME_FRONTEND_LLVM"
python3 -I ame-integration/scripts/fetch_llvm.py install buddy_ztt --install "$AME_ZTT_LLVM"

# 6. guest 链接器（可选）：只有生成 ELF 时需要。取得 LLD 21.0.0 并让 AME_LD_LLD 指向它，
#    见 ame-integration/docs/LLVM-TOOLCHAINS.md 第 4 节；只编译到汇编和目标文件时跳过

# 7. 检查工具链和环境（只读）：三个变量是否指向锁定的工具链，环境里有没有串用，源码和依赖是否就位
python3 -B ame-integration/scripts/check_toolchains.py
python3 -B ame-integration/scripts/build.py doctor

# 9 之前要准备 Buddy 的三个工具（buddy-opt、buddy-translate、buddy-llc），本仓库不分发它们。
# 新版 Buddy 从固定提交构建（需要 AME_FLATC 指向 flatc 2.0.8）；这条路径没有实跑过
git clone https://github.com/buddy-compiler/buddy-mlir.git "$AME_BUDDY_FP_SRC"
git -C "$AME_BUDDY_FP_SRC" checkout --detach 5081aad1e32ed9f5ebf96f30565b73f3c4c4eecb
python3 -B ame-integration/scripts/build.py buddy fp --jobs 2
#    已有与归档逐字节相同的三个工具时，改为登记（脚本逐个核对 SHA-256）：
#    python3 -B ame-integration/scripts/build.py register-buddy fp "<含三个工具的 bin 目录>"

# 8. 构建前端：从 $AME_TILELANG_SRC 构建到 $AME_WORK_ROOT/frontend（665 步；本机 2 路并行 39 分钟）
python3 -B ame-integration/scripts/build.py frontend --jobs 2

# 9. 运行算子编译流程（p0）：TileLang → Linalg → AME → LLVM IR → Ztt 汇编、目标文件和反汇编
python3 -B ame-integration/scripts/compile.py --backend fp --op pre_split_mixes --out runs/split-fp
python3 -B ame-integration/scripts/compile.py --backend fp --op pre_big_fuse --out runs/fuse-fp

# 10. 检查浮点 AME 指令（输出在 $AME_WORK_ROOT/runs/split-fp）
grep -c -E 'ame\.[a-z]' "$AME_WORK_ROOT/runs/split-fp/kernel.ame.mlir"                 # AME 操作 → 13
grep -n -E 'ame\.(mmul\.ew|madd\.ew)' "$AME_WORK_ROOT/runs/split-fp/kernel.ame.mlir"   # 浮点计算：mmul.ew、madd.ew 各 1 处
```

脚本把构建、输入和输出都放在 `AME_WORK_ROOT`（默认仓库下的 `.ame-work/`，已被忽略），输出目录必须是新的，脚本不覆盖已有成果；`--out runs/split-fp` 这样的相对路径以 `AME_WORK_ROOT` 为基准。更细的说明见[详细指南](ame-integration/README.md)（Python 环境、Buddy、ELF 的生成）和 [LLVM-TOOLCHAINS.md](ame-integration/docs/LLVM-TOOLCHAINS.md)（两套 LLVM 的取得、核对和分工）；检查指令的完整办法见第 10 节。

| 步骤 | 已验证的部分 | 未验证的部分 |
|---|---|---|
| 1 克隆 | 匿名 HTTPS 克隆 | — |
| 2、3 恢复源码、应用补丁 | 用公开上游的基线加三个补丁，得到的三个提交与原始提交哈希相同；`--submodules` 的完整检出 | — |
| 准备 Python 环境 | 归档实验用的是已有的包 | 在全新机器上按清单安装 |
| 4 前端 LLVM | 从官方地址下载、校验、解压；与归档所用的安装逐文件一致；TileLang 的 CMake 配置能识别新解压的目录 | 在另一台机器上执行 |
| 5 后端 LLVM | 用官方压缩包安装；与归档所用的安装逐文件一致；压缩包的 SHA-256 与 GitHub API 相同 | 重新下载（本轮复用了已有的压缩包） |
| 6 LLD | 二进制与公开仓库里的预编译包相同 | 取得命令没有重新执行 |
| 7 检查 | 8 种环境下的结果符合设计 | — |
| Buddy | 用已有的三个工具登记后完成编译 | `build.py buddy` 从源码构建 |
| 8 构建前端 | 本机独立构建，两个算子的各阶段产物与归档逐字节相同 | 全新机器 |
| 9 编译算子 | 同上 | 全新机器 |
| 10 检查 AME 指令 | 归档的运行里三个层次都是 13 条 | — |
| 端到端 | — | **全新环境完整编译复现：未验证** |

对应的记录在 [VALIDATION.md](ame-integration/docs/VALIDATION.md) 第 3–5 节（本机独立编译）、第 10 节（公开发布验证）和第 11 节（LLVM 工具链）。

## 8. 自动恢复 TileLang 源码

```bash
python3 -B ame-integration/scripts/bootstrap-upstream.py --dest <新目录> [--submodules] [--no-commit] [--own-identity]
```

脚本做的事：克隆上游 → 检出到基线 `23984e73…` 并核对 tree 哈希 → 逐个核对三个补丁的 SHA-256 并按顺序应用 → 核对每一步的 tree 哈希 → 建立分支和标签。默认模式下提交者身份和提交时间取自版本清单，所以得到的提交与原始提交**哈希完全相同**：

| 引用 | 提交 |
|---|---|
| `baseline/original` 分支、`baseline-original` 标签 | `23984e73683976e956a75339c8a0ee0881e18d0f` |
| `tl001` 标签 | `752adf4e889505b6ab6fc3e5504a072589d8da41` |
| `tl002` 标签 | `237be02e5216faba7ad1e067676846976509a734` |
| `tl003` 标签、`feature/wxr-tl001-003` 分支 | `07397f10d96685fac3f2f7b1ae95e8472b155ce1` |

`--own-identity` 用本机的 git 身份作为提交者（哈希会变，内容不变）；`--no-commit` 只把补丁应用到工作树，不产生提交。恢复完成后：

```bash
export AME_TILELANG_SRC="<恢复出的目录>"      # 之后所有脚本都用它找前端源码
git -C "$AME_TILELANG_SRC" rev-parse tl003    # 应为 07397f10d96685fac3f2f7b1ae95e8472b155ce1
```

**验证状态**：已验证（源码一致性）。用上游仓库的基线加三个补丁，得到的 `tl003` 是 `07397f10…`（tree `edb23546b169fe6d6e5847b4a01da63878d7f6f7`），与实验所用版本相同。

## 9. 前端及后端编译方法

```bash
# 前端：从 $AME_TILELANG_SRC 构建到 $AME_WORK_ROOT/frontend（665 步；本机 2 路并行 39 分钟）
python3 -B ame-integration/scripts/build.py frontend --jobs 2
python3 -B ame-integration/scripts/build.py frontend --configure-only   # 只做 CMake 配置并核对找到的 LLVM，不编译

# Buddy：登记已有的三个工具（逐个核对与归档相同的 SHA-256），或从固定提交构建
python3 -B ame-integration/scripts/build.py register-buddy fp "<含 buddy-opt、buddy-translate、buddy-llc 的 bin 目录>"
python3 -B ame-integration/scripts/build.py buddy fp --jobs 2          # 需要 AME_BUDDY_FP_SRC 和 AME_FLATC

# 编译算子：到 Ztt 汇编、目标文件和反汇编
python3 -B ame-integration/scripts/compile.py --backend fp --op pre_split_mixes --out runs/split-fp
python3 -B ame-integration/scripts/compile.py --backend fp --op pre_big_fuse   --out runs/fuse-fp
python3 -B ame-integration/scripts/compile.py --backend old --op pre_split_mixes --out runs/split-old   # 旧版对照

# 生成 guest ELF（需要输入和链接器；不会运行）
OPENBLAS_NUM_THREADS=1 "$AME_INPUT_PYTHON" -B ame-integration/inputs/generate.py \
  --op pre_split_mixes --case tilekernels-n512 --out "$AME_WORK_ROOT/test-inputs"
python3 -B ame-integration/scripts/compile.py --backend fp --op pre_split_mixes --out runs/split-fp-elf \
  --input-dir "$AME_WORK_ROOT/test-inputs/pre_split_mixes/tilekernels-n512"
```

`compile.py` 的流程（p0）：`tilelang.lower` → `buddy-opt --canonicalize --cse --llvm-request-c-wrappers` → `--lower-linalg-to-ame=target=gem5` → `--lower-ame` → Linalg/SCF 到 LLVM dialect → `buddy-translate --buddy-to-llvmir` → `buddy-llc`（`riscv64-unknown-elf`、`lp64d`、`+m,+a,+f,+d,+c,+xame,+xame-gem5`）→ `llvm-objdump -dr`。输出目录里每个阶段一个文件，另有 `reproduction.json` 记录所用提交、工具指纹、各文件 SHA-256 和 Ztt 统计。

**验证状态**：已验证（本机独立编译）。在源码树（tree `edb23546…`）上独立构建前端后，`pre_split_mixes` 和 `pre_big_fuse` 的 TIR、MLIR、LLVM IR、汇编、目标文件、驱动对象与归档逐字节相同，新生成的 ELF 与仿真所用 ELF 的 SHA-256 相同。Buddy 的“从源码构建”路径没有实跑。

## 10. AME 指令生成及检查方法

三个层次的个数应当一致。以 `pre_split_mixes`、新版 Buddy 为例：

```bash
# AME Dialect：kernel.ame.mlir 里 ame. 开头的操作 → 13
grep -c -E 'ame\.[a-z]' runs/split-fp/kernel.ame.mlir
# LLVM IR：llvm.riscv.ztt.* 的调用点（不含 declare 声明）→ 13
grep -v '^declare' runs/split-fp/03_kernel.ll | grep -c 'llvm\.riscv\.ztt\.'
# 机器码：目标文件反汇编里的 Ztt 指令 → 13
grep -c -E '\b(msettyp|mls\.rm|mmul\.ew|madd\.ew|mss\.rm|ame\.acquire|ame\.release)\b' runs/split-fp/05_kernel.dis
# 浮点计算指令
grep -n -E 'ame\.(mmul\.ew|madd\.ew)' runs/split-fp/kernel.ame.mlir
```

| 对象 | 后端 | AME 操作 | intrinsic 调用 | Ztt 指令 | 其中浮点计算 |
|---|---|---:|---:|---|---|
| `pre_split_mixes` | 新版 | 13 | 13 | `msettyp`×5、`mls.rm`×3、`mmul.ew`、`madd.ew`、`mss.rm`、`ame.acquire`、`ame.release` | 2 |
| `pre_big_fuse` | 新版 | 0 | 0 | 0 | 0 |
| `pre_split_mixes` | 旧版 | 0 | 0 | 0 | 0 |

编译结束时会打印 kernel 函数的 Ztt 统计，`reproduction.json` 里有完整记录；统计口径只有一个实现（`scripts/ame_ops.py`，Ztt v0.6 的 138 条指令清单）。不需要任何依赖也可以阅读归档示例：[AME Dialect](ame-integration/examples/pre_split_mixes.bench32/kernel.ame.mlir)、[Ztt 汇编](ame-integration/examples/pre_split_mixes.bench32/04_kernel.s)、[pre_big_fuse 的 AME 阶段](ame-integration/examples/pre_big_fuse.bench4096/kernel.ame.mlir)。

## 11. 算子测试及已有实验结果

两个官方算子来自 TileKernels（MIT）：`pre_split_mixes` 和 `pre_big_fuse`。测试输入由 `ame-integration/inputs/generate.py` 按用例定义和固定种子生成，并按 manifest 核对每个张量的 SHA-256。

| 实验 | 结果 | 数据 |
|---|---|---|
| TL-001/002/003 的优化效果 | 见第 3 节；数值与原始编译器逐位相同 | 各 TL 报告 |
| 新旧 Buddy 的编译结果 | 新版：`pre_split_mixes` 13 条 Ztt、`pre_big_fuse` 0 条；旧版：都是 0 条 | [BUDDY-001](ame-integration/reports/BUDDY-001/README.md) |
| 数值正确性（N512） | 12,288 个输出元素 0 个超出容限；`comb` 与 PyTorch FP32 参考逐位相同；`mmul.ew`、`madd.ew` 各实际执行 512 次 | [数值结果](ame-integration/results/buddy-002-numerical.md) |
| `pre_split_mixes` N512 Atomic | 旧 Buddy 2,206,378 cycles → 浮点 Buddy 2,598,740 cycles（**+17.78%**） | [周期数据](ame-integration/results/buddy-002-cycles.csv) |
| `pre_split_mixes` N512 Timing | 4,754,628 → 5,613,870 cycles（**+18.07%**） | 同上 |
| 性能退化根因 | S6 每个 4×4 tile 的 11 条 Ztt 指令外约 1,110 条标量指令；32,768 次边界判断 0 次越界 | [BUDDY-RCA-001](ame-integration/reports/BUDDY-RCA-001/README.md)、[指标表](ame-integration/results/buddy-rca-001-roi.csv) |

这些是**归档的实验结果**，本仓库不包含仿真环境，也没有为发布重新仿真。`pre_big_fuse` 只有静态对照，没有动态结果；结论不能外推到其它规模或硬件。

## 12. 编译器优化方案比较方法

```bash
cd "$AME_TILELANG_SRC"

# 每一次优化相对它的前一个版本
git diff baseline-original..tl001 -- src/ testing/     # TL-001
git diff tl001..tl002 -- src/ testing/                 # TL-002
git diff tl002..tl003 -- src/ testing/                 # TL-003
git diff baseline-original..tl003 -- src/ testing/     # 三次累计：5 个文件，+4350 / −304

# 从原始基线开始自己的方案，或在 TL-003 之上继续
git switch -c feature/my-plan-a baseline/original
git switch -c feature/my-plan-b tl003
# ……修改并提交之后：

# 比较两个方案的补丁序列，以及双方最终的源码树
git range-diff baseline-original..feature/wxr-tl001-003 baseline-original..feature/my-plan-a
git diff feature/wxr-tl001-003..feature/my-plan-a -- src/ testing/
git diff tl003..feature/my-plan-b -- src/ testing/
```

比较编译输出：`python3 -B ame-integration/scripts/compare-runs.py <目录 A> <目录 B>`，逐阶段比较 SHA-256，文本文件给出差异行数和第一处差异。比较时固定 Buddy、LLVM、链接器、算子和输入，只变前端；不同前端用不同的 `AME_FRONTEND_BUILD`。细节见[详细指南第 5 节](ame-integration/README.md)。

## 13. gem5 环境及实验说明

- 上游：https://github.com/OpenXiangShan/AME_gem5 ，分支 `ztt-v0.6-dev`，基础提交 `6677b2c8f6e76363050427009d47c5481f9e53bf`，目标 **Ztt v0.6**。
- **Atomic** 用的是该基础版本的二进制（SHA-256 前缀 `f6093eda3ccfad8f`）。
- **Timing** 用的是同一基础加三个本地源码差异（`src/cpu/simple/timing.cc`、`timing.hh`、`src/cpu/translation.hh`）的另一个二进制（`521f41094ff5b3d0`），不是原样上游；确切的构建命令没有留存。
- gem5 的简单 CPU 不模拟 AME 单元的执行延迟；Timing 下没有按阶段计时。

本仓库**不包含** gem5 源码、二进制、配置、补丁、仿真输出或 Trace，也不包含 Ztt 规范原文。说明见 [LLVM-and-gem5.md](ame-integration/docs/LLVM-and-gem5.md)。

## 14. 当前限制及待解决问题

1. **全新机器复现未验证**：没有在另一台机器上从零安装全部依赖并完整编译；Python 依赖只有直接版本，没有完整哈希锁。两套 LLVM 的公开来源、下载和安装内容已核对（[LLVM-TOOLCHAINS.md](ame-integration/docs/LLVM-TOOLCHAINS.md)）。
2. 没有从源码重建 LLVM 或 LLD；用 release/v0.1.11 的 LLVM 包构建前端是否得到相同输出也没有验证。两套 LLVM 按设计分开使用，不合并。
3. `pre_big_fuse` 的输入要逐字节复现需要 NumPy 2.3.5。
4. `pre_big_fuse` 的大部分循环没有被前端结构化成 Linalg；新版 Buddy 不支持 `exp`、`divf` 的映射。
5. 浮点 AME 路径目前比标量慢约 18%（N512 个案），后端优化尚未开展。
6. Timing gem5 的历史构建命令缺失。

## 15. 第三方依赖及使用许可

- **本人原创内容**（`ame-integration/` 下的脚本、文档、用例定义与 manifest、guest 驱动和启动汇编、示例和结果，以及三个补丁中新增的代码）按 [LICENSE](LICENSE) 提供使用：**任何人无需申请即可免费下载、编译、运行和测试，并用于技术学习和性能比较**。它不采用 MIT、Apache-2.0 等开源许可证；商业使用、向第三方再分发等其它权利由作者保留。
- **上游与第三方内容各守其许可**：补丁所修改的文件属于 TileLang-RISCV（MIT），应用补丁后上游原有的部分仍受 MIT 许可；Buddy-MLIR（Apache-2.0）、LLVM（Apache-2.0 with LLVM Exceptions）、TVM、TileKernels、AME_gem5 等按各自许可从上游取得。详见 [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)。
- **本仓库不含 TileLang-RISCV 源码和 Git 历史**，因此不分发 NVIDIA `cuda.h`（它是上游基线的一部分，构建前端时需要）。恢复源码时它直接来自上游公开仓库，其许可依据记录在 [THIRD-PARTY.md](ame-integration/docs/THIRD-PARTY.md)。
- 三个补丁的作者、日期和提交说明原样保留。
