# TileLang-RISCV：浮点 AME 集成与复现指南

本仓库保存三次前端修改的补丁、从上游固定基线恢复源码的脚本，以及与上游 Buddy-MLIR 对接的编译配方；不含 TileLang-RISCV 的源码和 Git 历史（方案 B）。目的：比较前端优化、观察 Linalg/AME/LLVM IR 的变化、生成面向 Ztt v0.6 的汇编和 guest ELF。**不是低延迟 AME 实现，也不分发仿真环境。**

**当前状态（2026-12-30）**：仓库已公开。源码恢复已验证：公开上游的基线加三个补丁，得到的三个提交与原始提交哈希完全相同。本机独立编译已在同一份源码树（tree `edb23546…`）上完成：不使用原研究工程的任何前端产物、算子 MLIR、汇编或 ELF，独立构建前端并重新编译两个算子，各阶段与归档逐字节相同，见 [VALIDATION.md](docs/VALIDATION.md)。两套 LLVM 的公开来源已落实，归档所用的两个安装与官方发行包逐文件相同（[LLVM-TOOLCHAINS.md](docs/LLVM-TOOLCHAINS.md)）。第三层（全新 Ubuntu 环境）**尚未验证**，缺口列在第 6 节。

```text
官方 TileKernels 算子 → TileLang/TVM TIR → TileLang-RISCV 通用 MLIR
  → Buddy canonicalize / Linalg → AME Dialect → LLVM dialect
  → LLVM IR → RV64/Ztt 汇编和目标文件 → guest ELF（可选）
```

## 1. 四个前端版本

| 标签 | 完整 Git 提交 | 内容 |
|---|---|---|
| `baseline-original` | `23984e73683976e956a75339c8a0ee0881e18d0f` | 原始前端，不含三次修改 |
| `tl001` | `752adf4e889505b6ab6fc3e5504a072589d8da41` | 识别裸 `T.Parallel`，生成并行 `linalg.generic`；`MatchBareParallelElementwiseNest` / `CheckElementwiseNestAccesses`。见 [TL-001](reports/TL-001/README.md)。 |
| `tl002` | `237be02e5216faba7ad1e067676846976509a734` | 识别合法常量偏移、子视图和固定下标的标量输入；`ClassifyIndices` / `ValidateBufferForPattern` / `TryLowerElementwiseLoopNest`。见 [TL-002](reports/TL-002/README.md)。 |
| `tl003` | `07397f10d96685fac3f2f7b1ae95e8472b155ce1` | 共享内存读写分析、阶段对齐及线程分区折叠；`BufferAccessVisitor` / `AlignIfElsePhaseOffsets` / `ReplayEquivalenceAnalyzer`。见 [TL-003](reports/TL-003/README.md)。 |

功能源码都在 `src/target/codegen_riscv.cc`（[TL-003 时的文件](https://github.com/RuyiAI-Stack/tilelang-riscv/blob/07397f10d96685fac3f2f7b1ae95e8472b155ce1/src/target/codegen_riscv.cc)），每次提交另有对应的测试（`testing/python/riscv/codegen_ops/`）。三个提交是线性的，各自与直接父提交可比较。用 `scripts/bootstrap-upstream.py` 恢复后，本地有 `baseline/original` 分支（原始基线）、`feature/wxr-tl001-003` 分支（固定在 `tl003`）和四个标签；提交哈希与原始提交相同。基线到 `tl003` 的累计改动是 5 个文件、+4350 / −304 行，其中功能源码 `codegen_riscv.cc` +3,028 / −302。

## 2. 环境和依赖

- **主机**：归档实验使用 Ubuntu 24.04 x86_64（WSL）、CPython 3.12.3、GCC 13.3.0、CMake 3.28.3、Ninja 1.11.1。需要 C/C++ 工具链、Python 3.12 开发头文件、Git、rsync、curl、系统 libzstd（取得 LLVM 包用）、zlib 开发文件、Python 包 Cython 和 z3-solver（含 C++ 头文件和库）。完整前端构建 665 步，本机 2 路并行实测 39 分钟，单个编译进程峰值内存约 2 GB。RISC-V 代码由 LLVM 交叉生成，不需要 RISC-V 主机，也不用 CUDA/ROCm/Metal。
- **TileLang 源码**：用 `scripts/bootstrap-upstream.py` 从公开上游的固定基线加 [patches/](patches/) 恢复到独立目录，并用 `AME_TILELANG_SRC` 指向它（见下面的命令）。
- **依赖子模块**（`git submodule update --init -- 3rdparty/tvm 3rdparty/TileKernels`，再对 `3rdparty/tvm` 执行 `git submodule update --init --recursive`）：

| 子模块 | 上游 | 固定提交 | 本流程是否需要 | 大小 |
|---|---|---|---|---|
| `3rdparty/tvm` | https://github.com/TileLang/tvm | `882a774844993d103ae6e317ba3c7bbb5952b662` | **需要**：前端运行库和 Python 包由它构建 | 约 50 MB、4,276 个文件，另含 dmlc-core、rang、zlib、tvm-ffi（dlpack、libbacktrace）等嵌套依赖 |
| `3rdparty/TileKernels` | https://github.com/deepseek-ai/TileKernels | `36d9e45d38e204ebb87e6f6e833821eee0482fe5` | **需要**：两个官方算子的源码 | 约 1.1 MB、127 个文件 |
| `3rdparty/TileOPs` | https://github.com/tile-ai/TileOPs | `67250e8172fa4a97c3ab7cb5b6c269169f12299b` | 不需要 | 本机未检出 |
| `3rdparty/cutlass` | https://github.com/NVIDIA/cutlass | `b2dd65dc864e09688245b316ac46c4a6cd07e15c` | 不需要（缺省时只有运行时提示） | 本机未检出 |
| `3rdparty/composable_kernel` | https://github.com/ROCm/composable_kernel | `b38bb492a1a55b5abb0c345962143c0f9c482cfb` | 不需要 | 本机未检出 |

`build.py` 对前两项逐个核对：做了 git 检出时要求 HEAD 等于固定提交、嵌套子模块也在固定版本；只复制了目录内容时要求与 [versions.yaml](versions.yaml) 记录的内容指纹逐文件相同。官方算子文件还要与记录的 SHA-256 相同。输入基准结构的来源是 TileKernels 的另一个提交 `c1cf914a…`，它不替代算子源码版本。
- **两套 LLVM/MLIR 24.0.0git**：都通过环境变量给出含 `bin/llvm-config` 的安装根，脚本会核对版本、构建 targets 和 20 个样本文件的 SHA-256。两者都是 Buddy-MLIR 的官方预编译包，用 `scripts/fetch_llvm.py install` 下载、校验并解压到新目录；来源、命令和两套包的差异见 [LLVM-TOOLCHAINS.md](docs/LLVM-TOOLCHAINS.md)。

| 用途 | 变量 | 归档使用的安装 | 来源与获取 |
|---|---|---|---|
| 构建 TileLang 前端 | `AME_FRONTEND_LLVM` | Buddy `release/v0.1.0` 的 LLVM 包：RISCV/X86、Release、静态、assertions OFF（约 5 GB）；发布记录的源码指针 `3845a20590afedfbece4d000f97a6cfbbea3bf43` | [官方发布资产](https://github.com/buddy-compiler/buddy-mlir/releases/download/release/v0.1.0/llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.gz)，SHA-256 `fe7a9f3dde466decbfa50fc8f89494dcfc401b31826f8a8b513562aa37edaabd`；`python3 -I ame-integration/scripts/fetch_llvm.py install frontend_mlir --install <新目录>` 自动下载、校验、解压。归档所用安装与官方包逐文件相同。不要换成下面的包或普通发行版：用 v0.1.11 的包构建前端是否得到相同输出没有验证 |
| 构建 Buddy，以及 clang、llvm-mc、llvm-objdump | `AME_ZTT_LLVM` | Buddy `release/v0.1.11` 配套的 LLVM 包（RISCV/NVPTX/AMDGPU/X86，约 5.8 GB），对应源码提交 `163d6a753b583aa6b216cd54da198e2769d249c6` | [官方发布资产](https://github.com/buddy-compiler/buddy-mlir/releases/download/release/v0.1.11/llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.zst)，SHA-256 `1fe28f9b7286e37b972e804916f705705a5f0a329c10036bab21fd7cbde76657`；`python3 -I ame-integration/scripts/fetch_llvm.py install buddy_ztt --install <新目录>` 自动校验并用系统 libzstd 解压。归档所用安装与官方包逐文件相同 |
| guest ELF 链接 | `AME_LD_LLD` | LLD **21.0.0**（AME_gem5 配套工具链，SHA-256 前缀 `1defc0681850`） | 来自 [OpenXiangShan/AME_llvm@22c930a6](https://github.com/OpenXiangShan/AME_llvm/tree/22c930a6825636cfeb0c3db676d3cf8b57375cfa) 的预编译工具链，随 [AME_gem5](https://github.com/OpenXiangShan/AME_gem5) 的 `toolchain/install/bin/ld.lld`；取得命令见 [LLVM-TOOLCHAINS.md](docs/LLVM-TOOLCHAINS.md) 第 4 节。不做 ELF 时不需要 |

两套 24.0.0git 来自 Buddy 的两个不同发布（`release/v0.1.0` 和 `release/v0.1.11`），源码指针、构建 targets、工具和库都不同，不是同一个安装换了目录；前端包不识别 `+xame`，不能拿去做后端。上游文档和 CI 的做法就是前端使用 `release/v0.1.0` 这一份，与归档实验相同；换成 `release/v0.1.11` 的包构建前端是否产生相同的前端输出**未验证**。取得、核对和逐项差异见 [LLVM-TOOLCHAINS.md](docs/LLVM-TOOLCHAINS.md)，依据见 [身份核对](docs/LLVM-and-gem5.md)。
- **Buddy-MLIR**（https://github.com/buddy-compiler/buddy-mlir，源码无自主修改）：新版 `5081aad1e32ed9f5ebf96f30565b73f3c4c4eecb`（[PR #1149](https://github.com/buddy-compiler/buddy-mlir/pull/1149)，浮点 AME）；旧版 `a10fd4d4be34a49c89d5cbf52f158c7284cbac0d`（`release/v0.1.11`，只作对照）。不要换成上游 HEAD。两种取得方式：
  1. **使用已有的三个工具**（本机验证采用）：`python3 -B ame-integration/scripts/build.py register-buddy fp <含 buddy-opt、buddy-translate、buddy-llc 的 bin 目录>`。脚本逐个核对与归档相同的 SHA-256，再复制到工作目录；不需要 flatc。
  2. **从固定提交构建**：`git clone` 后 `git checkout --detach <提交>`，设置 `AME_BUDDY_FP_SRC`（或 `AME_BUDDY_OLD_SRC`）和 `AME_FLATC`（flatc 2.0.8），执行 `python3 -B ame-integration/scripts/build.py buddy fp --jobs 2`。**这条构建路径没有实跑过。** 新版源码里的 llvm 子模块指针是 `b6987179…`，与实验实际使用的 `163d6a75…` 包相差一个 BDLAME 提交（27 个文件）；新旧两版 Buddy 都用这个包构建，**不要初始化新版 Buddy 的 llvm 子模块来替代它**。
- **Python**：新建自己的 Python 3.12 虚拟环境，按 [运行时直接版本清单](env/requirements-runtime.txt) 安装；它不是带哈希的完整依赖锁。归档环境的直接依赖版本为 apache-tvm-ffi 0.1.9、torch 2.9.1+cu130、NumPy 2.5.4、z3-solver 4.15.4.0、Cython 3.3.0。`AME_PYTHON` 指向这个解释器；纯编译和数值参考不需要 GPU。不要复用别的工程的虚拟环境或 `.pth` 文件。
- **测试输入**：用 [inputs/generate.py](inputs/generate.py) 重新生成，脚本按 manifest 核对每个张量的字节数和 SHA-256。`pre_split_mixes` N512 用 NumPy 2.5.4 生成的张量与归档逐字节相同；`pre_big_fuse` N512/H4096 的 `gemm_out_mul` 与归档的 NumPy **2.3.5** 结果相差最低位（最大约 1.2e-8），要逐字节复现归档输入需要 NumPy 2.3.5（[造数环境清单](env/requirements-input.txt)），或使用已有的归档输入。

以下命令在仓库根目录执行。`local.env` 被 Git 忽略。全新机器上按这些命令从零走通还没有验证，逐步的验证范围见仓库根目录 README 第 7 节。

```bash
cp ame-integration/env/local.env.example ame-integration/env/local.env   # 按本机路径填写
source ame-integration/env/local.env

# Python 3.12 环境（AME_PYTHON 指向它）；torch 的 cu130 版本需要你自己的包源，见清单里的注释
python3.12 -m venv "$AME_WORK_ROOT/venv"
"$AME_PYTHON" -m pip install -r ame-integration/env/requirements-runtime.txt

# 两套 LLVM：从官方 Release 下载、校验并解压到 local.env 里填的新目录（目录已存在时跳过，脚本不覆盖）
python3 -I ame-integration/scripts/fetch_llvm.py install frontend_mlir --install "$AME_FRONTEND_LLVM"
python3 -I ame-integration/scripts/fetch_llvm.py install buddy_ztt --install "$AME_ZTT_LLVM"
python3 -B ame-integration/scripts/check_toolchains.py       # 三个工具链变量是否正确，环境里有没有串用

# 源码：公开上游基线 23984e73 + 三个补丁 → 与原始 TL-001/002/003 哈希相同的提交和标签；
# --submodules 同时检出两个必需的子模块（也可以按上一条的说明手工检出）
python3 -B ame-integration/scripts/bootstrap-upstream.py --dest "$AME_TILELANG_SRC" --submodules

# 新版 Buddy 的源码（三个工具的取得见上面的 Buddy 一节；只在生成 ELF 时才需要设置 AME_LD_LLD）
git clone https://github.com/buddy-compiler/buddy-mlir.git "$AME_BUDDY_FP_SRC"
git -C "$AME_BUDDY_FP_SRC" checkout --detach 5081aad1e32ed9f5ebf96f30565b73f3c4c4eecb

# 只读检查：源码提交、依赖状态、两套 LLVM 指纹、Buddy 工具和链接器
python3 -B ame-integration/scripts/build.py doctor
```

所有构建、安装前缀、输入和运行输出都放在 `AME_WORK_ROOT`（默认 `.ame-work/`，被 Git 忽略）；输出目录必须是新的，脚本不覆盖已有成果。

## 3. 构建和编译两个测试算子

```bash
# 前端：从 $AME_TILELANG_SRC 指向的源码构建（665 步）
python3 -B ame-integration/scripts/build.py frontend --jobs 2
# Buddy：已有工具（见上）或从源码构建（后者没有实跑过）
python3 -B ame-integration/scripts/build.py register-buddy fp "<已有 Buddy 的 bin 目录>"
python3 -B ame-integration/scripts/build.py register-buddy old "<已有旧版 Buddy 的 bin 目录>"   # 可选，仅对照
python3 -B ame-integration/scripts/build.py buddy fp --jobs 2          # 从源码构建；需要 AME_BUDDY_FP_SRC 和 AME_FLATC

# 编译到 Ztt 汇编、目标文件和反汇编；不需要输入二进制和链接器
python3 -B ame-integration/scripts/compile.py --backend fp --op pre_split_mixes --out runs/split-fp
python3 -B ame-integration/scripts/compile.py --backend fp --op pre_big_fuse   --out runs/fuse-fp
python3 -B ame-integration/scripts/compile.py --backend old --op pre_split_mixes --out runs/split-old   # 可选，旧版 Buddy 对照
```

[构建入口](scripts/build.py)的前端参数来自归档：Release、GCC/G++、`TILELANG_RISCV_MLIR_MODE=ON`、`TILELANG_RISCV_LLVM_ROOT` 指向前端开发包、`LLVM_DIR`/`MLIR_DIR` 由 CMake 从它解析；开启 Z3/PyPI Z3，关闭 CUDA、ROCm、Metal、libbacktrace；目标 `tilelang` 和 `tilelang_cython_wrapper`。它从不带 `.git` 的源码镜像配置，避免 CMake 自动更新其它子模块；集成目录和任何既有构建产物不进入镜像。Buddy 的参数与归档一致：Ninja、Release、`LLVM_ENABLE_ASSERTIONS=ON`、`LLVM_DIR`/`MLIR_DIR` 指向 Ztt LLVM 包、关闭 Buddy tests 与 Python 包、`BUDDY_PACKAGE_VERSION=0.1.11`、`FLATC_EXECUTABLE`、RPATH `$ORIGIN/../lib`，新版另外把同时进行的链接数限制为 1。构建或登记后在工作目录写 `identity.json`，记录提交、CMake 参数、实际 LLVM 指纹、CMake 实际找到的 LLVM 和产物哈希；配置日志里的 LLVM 与 `AME_FRONTEND_LLVM` 不同时脚本直接报错。只想确认新取得的 LLVM 能被识别时，用 `python3 -B ame-integration/scripts/build.py frontend --configure-only`：只做 CMake 配置和这项核对，不编译。

[编译入口](scripts/compile.py)的 p0 流程：

1. `tilelang.lower(func, target="riscv")` 导出 `kernel.tir`、`kernel.mlir`；导出进程只使用本次构建的源码快照和运行库，并记录实际 import 的 TileLang/TVM/TileKernels 与实际加载的编译器库，脚本逐项核对。
2. `buddy-opt --canonicalize --cse --llvm-request-c-wrappers` → `--lower-linalg-to-ame=target=gem5` → `--lower-ame`。
3. `--convert-linalg-to-loops --convert-scf-to-cf --expand-strided-metadata --lower-affine --convert-math-to-libm --convert-math-to-llvm --convert-arith-to-llvm --convert-cf-to-llvm --convert-func-to-llvm --finalize-memref-to-llvm --reconcile-unrealized-casts`。
4. `buddy-translate --buddy-to-llvmir`；`buddy-llc -mtriple=riscv64-unknown-elf -mattr=+m,+a,+f,+d,+c,+xame,+xame-gem5 -target-abi=lp64d -code-model=medium -verify-machineinstrs` 生成 `.s` 与 `.o`；`llvm-objdump -dr` 反汇编。

| 输出文件 | 查看什么 |
|---|---|
| `kernel.tir`、`01_lowered.tir`、`kernel.mlir` | TileLang 原始/降低后 TIR 和通用 MLIR |
| `linalg.mlir`、`kernel.ame.mlir` | AME 映射前后：generic 是否被转换、是否出现 `ame.mmul.ew` / `ame.madd.ew` |
| `01_ame_lowered.mlir`、`02_llvm.mlir`、`03_kernel.ll` | AME → `llvm.riscv.ztt.*`、LLVM dialect、LLVM IR |
| `04_kernel.s`、`04_kernel.o`、`05_kernel.dis` | Ztt 汇编、可重定位目标文件和反汇编 |
| `reproduction.json` | 前端与 Buddy 提交、实际 LLVM 指纹、各文件 SHA-256、kernel 函数的静态 Ztt 统计 |

静态对照：`pre_split_mixes`（冻结前端 + 新版 Buddy，p0）的 kernel 函数有 **13 条静态 Ztt 指令**，其中 FP32 `mmul.ew`、`madd.ew` 各 1 条；`pre_big_fuse` 为 **0 条**。无需依赖即可阅读归档的 [pre_split_mixes AME](examples/pre_split_mixes.bench32/kernel.ame.mlir) 与 [Ztt 汇编](examples/pre_split_mixes.bench32/04_kernel.s)，以及 [pre_big_fuse 的 AME 阶段文本](examples/pre_big_fuse.bench4096/kernel.ame.mlir)。归档示例只供阅读，脚本不把它们当作输入。

### 可选：生成 guest ELF

```bash
# 生成输入（需要链接器时再做）
OPENBLAS_NUM_THREADS=1 "$AME_INPUT_PYTHON" -B ame-integration/inputs/generate.py \
  --op pre_split_mixes --case tilekernels-n512 --out "$AME_WORK_ROOT/test-inputs"
OPENBLAS_NUM_THREADS=1 "$AME_INPUT_PYTHON" -B ame-integration/inputs/generate.py \
  --op pre_big_fuse --case tilekernels-n512-h4096 --out "$AME_WORK_ROOT/test-inputs"

# 设置 AME_LD_LLD；--input-dir 指向含 <张量>.bin 和 manifest.json 的用例目录
python3 -B ame-integration/scripts/compile.py --backend fp --op pre_split_mixes --out runs/split-fp-elf \
  --input-dir "$AME_WORK_ROOT/test-inputs/pre_split_mixes/tilekernels-n512"
python3 -B ame-integration/scripts/compile.py --backend fp --op pre_big_fuse --out runs/fuse-fp-elf \
  --input-dir "$AME_WORK_ROOT/test-inputs/pre_big_fuse/tilekernels-n512-h4096"
```

脚本把输入嵌入 guest C 驱动（`-target riscv64 -march=rv64gc -mabi=lp64d -O2 -ffreestanding -ffp-contract=off`，官方内核 ABI），用 `llvm-mc` 汇编 `_start` 与输出封装，最后 `ld.lld -m elf64lriscv -static -e _start --no-relax` 链接成静态裸机 ELF，并输出 `06_linked.dis`。**不会运行 ELF。** 换用其它链接器必须加 `--allow-different-linker`，结果视为试验性，不能按原归档认定 ELF 或周期等价。

## 4. 既有正确性、性能和根因

AME_gem5 官方仓库：[OpenXiangShan/AME_gem5](https://github.com/OpenXiangShan/AME_gem5)，实际分支 `ztt-v0.6-dev`、基础提交 `6677b2c8f6e76363050427009d47c5481f9e53bf`，目标 **Ztt v0.6**。Atomic 对应干净基础版本的归档二进制；Timing 对应同一基础加三个本地 Timing 源码差异的另一份二进制，不是原样上游，确切构建命令未留存。详见 [说明](docs/LLVM-and-gem5.md)；**不分发 gem5、配置、补丁、完整输出或 Trace**，仿真环境的重建不在本仓库范围内。

| N512，冻结前端不变 | 旧 Buddy ROI cycles | 浮点 Buddy ROI cycles | 变化 |
|---|---:|---:|---:|
| Atomic | 2,206,378 | 2,598,740 | **+17.78%** |
| Timing | 4,754,628 | 5,613,870 | **+18.07%** |

归档确认 `pre_split_mixes` 的 `mmul.ew` / `madd.ew` 各实际执行 512 次，三输出与旧版逐位相同并通过原数值容差验收。**新版后端未经本地性能优化、没有带来加速**：S6 的栈中转、标量打包/拆包和边界判断是主要新增开销。`pre_big_fuse` 只是 p0 的静态对照，没有参加该次动态验收；不能用 N512 的结果推断其它规模或硬件。

拿到自己授权环境里同一用例的 guest 文本日志后，可以离线核对 `pre_split_mixes` 的三个输出（PyTorch FP32 参考，`rtol=2e-6`、`atol=2e-7`，另列逐位差异数）：

```bash
"$AME_PYTHON" -B ame-integration/scripts/check_outputs.py \
  --input-dir "<用例目录>" --log "<guest 输出日志>"
```

这个检查器不依赖 MutaKernel，也不是 BUDDY-002 的原验收程序；用它重算归档日志得到与归档相同的结果（[VALIDATION.md](docs/VALIDATION.md)）。[静态验证](reports/BUDDY-001/README.md) · [数值与性能](reports/BUDDY-002/README.md) · [RCA](reports/BUDDY-RCA-001/README.md) · [结果目录](results/)。

## 5. 比较源码及编译结果

```bash
git diff baseline-original..tl001 -- src/ testing/        # 也可换成 tl001..tl002、tl002..tl003、baseline-original..tl003

# 同事基于原始前端创建自己的方案（只在自己的检出里执行）
git switch -c feature/colleague-a baseline/original
# 双方都有提交后：比较补丁序列，以及分叉双方的最终源码树
git range-diff baseline/original..feature/wxr-tl001-003 baseline/original..feature/colleague-a
git diff feature/wxr-tl001-003..feature/colleague-a -- src/ testing/ cmake/ CMakeLists.txt

# 比较两次编译输出：逐阶段 SHA-256；文本文件给出差异行数和第一处差异
python3 -B ame-integration/scripts/compare-runs.py "$AME_WORK_ROOT/runs/split-fp" "$AME_WORK_ROOT/runs/split-old"
```

比较不同提交时，把各自的提交检出到独立 worktree，用 `AME_TILELANG_SRC` 指向目标检出，并分别为每个前端设置不同的 `AME_FRONTEND_BUILD`；每个检出都要初始化固定子模块。固定 Buddy、LLVM、链接器、算子与输入，只变前端；要比较后端就反过来固定前端。GitHub Compare 的三点 diff 是“共同祖先到比较端”，比较分叉双方的最终树请用两点 `git diff`。`compare-runs.py` 的 `identical` 是逐字节相同，`path-only` 是只有汇编/反汇编文件头里的本机路径不同，`different` 需要自己判断是否语义等价。今后若要比较性能，再固定 gem5 二进制、配置和 ROI，并先检查输出。

## 6. 已验证范围与未解决的问题

使用许可见仓库根目录的 [LICENSE](../LICENSE)，第三方许可见 [THIRD-PARTY-NOTICES.md](../THIRD-PARTY-NOTICES.md)。

| 层次 | 状态 |
|---|---|
| 第一层：源码可恢复 | **已验证**。上游基线加三个补丁得到的三个提交与原始 TL-001/002/003 哈希完全相同；在公开上游的基线提交上也复现了 `07397f10…` |
| 第二层：本机独立编译 | **已验证**（[VALIDATION.md](docs/VALIDATION.md)）。在含同一源码树（tree `edb23546…`）的独立副本里构建前端；两个算子经新版 Buddy 重新编译，各阶段与归档逐字节相同 |
| 第三层：全新 Ubuntu 环境 | **未验证**。缺口：① 在全新机器上从官方 Release 安装两套 LLVM 和 LLD、构建前端和 Buddy、编译算子的完整流程没有端到端跑通（两套 LLVM 的公开来源和安装内容、LLD 21.0.0 的公开来源已核对，见 [LLVM-TOOLCHAINS.md](docs/LLVM-TOOLCHAINS.md)）；② 从源码重建 LLVM 或 LLD 没有验证；③ Python 依赖只有直接版本，没有完整哈希锁；④ Buddy 从源码构建的脚本路径未实跑；⑤ `pre_big_fuse` 输入逐字节复现需要 NumPy 2.3.5；⑥ Timing gem5 的历史构建命令缺失（仅影响历史 Timing 周期的精确复现） |
