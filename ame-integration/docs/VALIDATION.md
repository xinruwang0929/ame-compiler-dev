# 独立发布副本的本机编译验证（第二层）

> 第 1–8 节记录在方案 A 的独立副本（`~/ame-compiler-dev-share`）里完成的第二层验证；第 9 节是方案 B 发布目录（`~/ame-compiler-dev-publish`）的源码恢复验证。两处用的源码树相同（tree `edb23546…`）。第 10 节是公开发布验证，第 11 节是 LLVM 工具链的来源核对。

日期 2026-12-30。范围：在发布副本 `ame-compiler-dev-share` 内，用它自己的源码和脚本、只读复用本机已有的工具链，**重新构建前端并重新编译两个官方算子**，再与归档结果逐阶段比较。没有使用原研究工程的任何前端产物、算子 MLIR、汇编或 ELF 作为输入（它们只作为对照的只读参照）；没有重建 LLVM 或 Buddy，没有运行 gem5，没有提交或推送。所有产物在 `.ame-work/`（被 Git 忽略，约 1.4 GB）。

## 1. 结论

- **前端从发布副本的 TL-003 源码独立构建成功**：665 步全部完成，0 个错误。
- **两个算子重新编译的全部阶段与归档逐字节相同**：TIR、前端 MLIR、Linalg、AME Dialect、LLVM dialect、LLVM IR、目标文件、汇编共 10 个阶段文件全部 `identical`；目标文件反汇编 `05_kernel.dis` 只有文件头里的路径和开头空行不同。
- **新 ELF 与归档逐字节相同**：`pre_split_mixes`（新版 Buddy）= BUDDY-002 仿真用的 ELF；`pre_split_mixes`（旧版 Buddy）= 历史 A1/A2 仿真用的 ELF；`pre_big_fuse` N512/H4096（新版 Buddy）= 2026-12-26 归档的 ELF。
- **静态对照**：`pre_split_mixes` 重新生成 **13 条静态 Ztt 指令**（含 FP32 `mmul.ew`、`madd.ew` 各 1 条）；`pre_big_fuse` 为 **0 条**，与归档一致。
- 没有发现需要修改编译器或参数的差异；修复的都是发布副本里集成脚本的问题（第 6 节）。

## 2. 验证环境

| 项目 | 实际使用 | 核对方式 |
|---|---|---|
| 源码 | 发布副本 `main` = `07397f10d96685fac3f2f7b1ae95e8472b155ce1`，tree `edb23546b169fe6d6e5847b4a01da63878d7f6f7`；功能源码、测试、gitlink 未改 | `build.py` 检查工作树：只有根 `README.md`、`.gitignore` 和 `ame-integration/` 有变化 |
| 依赖源码 | `3rdparty/tvm`（4,276 个文件）、`3rdparty/TileKernels`（127 个文件）为普通目录副本：从本机的上游检出 `~/tilelang-riscv-upstream/src/3rdparty/` 复制，排除 `__pycache__`。两份内容与原研究工程里的副本逐文件相同 | `build.py` 按内容指纹核对（tvm `197a2020…`、TileKernels `46cd5cec…`）；官方算子文件 SHA-256 与记录相同。其余三个子模块为空，本流程不需要 |
| 前端 LLVM | `AME_FRONTEND_LLVM` = 本机前端开发包（`~/tilelang-riscv-work/toolchain`） | 9 个样本文件哈希、`llvm-config --version/--prefix/--targets-built` 与版本清单一致；CMake 输出 “Using LLVM/MLIR toolchain for riscv” 指向它 |
| Buddy 与 guest 工具 | `AME_ZTT_LLVM` = Buddy `release/v0.1.11` 的 LLVM 包（`~/tilelang-riscv-upstream/toolchain/llvm-0.1.11`） | 11 个样本文件哈希、版本、targets 与清单一致 |
| Buddy 工具 | 旧版 `a10fd4d4…`、新版 `5081aad1…` 各三个工具，**从已有安装只读复制**到 `.ame-work/buddy-{old,fp}/prefix`，没有重新构建 | `build.py register-buddy` 逐个核对六个工具的 SHA-256 与归档相同 |
| 链接器 | `AME_LD_LLD` = `~/AME_gem5/toolchain/install/bin/ld.lld`（LLD 21.0.0） | SHA-256 与归档相同 |
| Python | 在 `.ame-work/venv` 新建的 Python 3.12.3 环境；只通过一个本机 `.pth` 引用两个已有的共享依赖目录（apache-tvm-ffi 0.1.9、torch 2.9.1+cu130、NumPy 2.5.4、z3-solver 4.15.4.0、Cython 3.3.0）。没有使用原研究工程的虚拟环境 | 导出记录的包版本与归档相同 |
| 主机资源 | 开始时可用内存约 1.0 GB、32 核、磁盘 872 GB 空闲，另有其它会话在运行 → 采用 2 路并行 | 构建期间峰值驻留 2.06 GB（单个进程） |

## 3. 前端构建

命令：`python3 -B ame-integration/scripts/build.py frontend --jobs 2`（输出 `.ame-work/frontend/`，463 MB）。

| 项目 | 结果 |
|---|---|
| 实际源码 | 提交 `07397f10…`，tree `edb23546…`；从不带 `.git` 的源码镜像 `.ame-work/frontend/src` 配置 |
| CMake 参数 | `-G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_COMPILER=gcc -DCMAKE_CXX_COMPILER=g++ -DPython_EXECUTABLE=<验证环境的 python> -DUSE_CUDA=OFF -DUSE_ROCM=OFF -DUSE_METAL=OFF -DTILELANG_RISCV_MLIR_MODE=ON -DTILELANG_RISCV_LLVM_ROOT=<前端 LLVM> -DUSE_LIBBACKTRACE=OFF -DUSE_Z3=ON -DUSE_PYPI_Z3=ON -DZ3_ROOT=<z3 包目录> -DZ3_INCLUDE_DIR=<z3>/include -DZ3_LIBRARY=<z3>/lib/libz3.so`（与归档构建的参数相同，只有路径不同） |
| 实际 LLVM | 前端开发包；只有 `src/target/codegen_riscv.cc` 这一个编译单元包含它的头文件（262 个 LLVM/MLIR 头文件，另有 85 个 TVM 头文件）；651 个目标文件中没有用到 Buddy 的 LLVM 包，也没有引用原研究工程路径 |
| 结果 | 665/665 步完成，0 个错误；711 行警告，其中 708 行是上游 MLIR `OpBuilder::create` 的弃用警告 |
| 耗时 | 2,352 秒（39 分 12 秒），2 路并行；用户态 3,934 秒 |
| 产物 | `libtilelang.so` 40,242,632 B（SHA-256 `dced3af5b8c3…`）、`libtvm.so` 69,872,872 B（`4495a472197f…`）、`libtvm_ffi.so` 1,219,336 B（`b47ba78713ca…`）、`tilelang_cython_wrapper…so` 240,584 B（`ed74450ac210…`）；记录在 `identity.json` |
| 运行库依赖 | `libtilelang.so` 需要 `libtvm.so`、`libtvm_ffi.so`；`libtvm.so` 需要 `libtvm_ffi.so`、`libz3.so.4.15`；其余是系统库 |
| Python 导入位置 | 导出进程记录 `tilelang` 来自 `.ame-work/frontend/src/tilelang`，`tvm` 来自 `.ame-work/frontend/src/3rdparty/tvm/python`，`tile_kernels` 来自同一快照；加载的是本次构建的 `libtilelang.so`/`libtvm.so`，不是归档的那两份 |

重新构建的前端动态库与归档的库**不是逐字节相同**（`libtilelang.so` 大小相同但约 423 万字节不同，`libtvm.so` 大小相差 4,096 字节）；差异没有逐项定位（构建目录路径嵌入、布局等）。可比性由下面的导出结果证明。

NVIDIA `cuda.h` 在构建中的角色：651 个目标文件里有 **29 个**包含 `stubs/vendor/cuda.h`：`src/target/codegen_riscv.cc.o`，`src/op/` 下 13 个（`builtin`、`copy`、`fill`、`gemm`、`reduce`、`utils` 等），`src/transform/` 下 15 个（`layout_inference`、`lower_tile_op`、`pipeline_planning` 等）。它只提供 CUDA 驱动 API 的类型声明，不产生 RISC-V 目标代码；但**从源码构建前端时必须存在**，它随上游基线源码一起取得。

## 4. 两个算子的编译结果

每条命令都调用 `python3 -B ame-integration/scripts/compile.py`，p0 流程（见 README）。每条 41–56 秒，退出码 0。比较工具为 `scripts/compare-runs.py`。

| 算子 / 后端 | 输入 | TIR、前端 MLIR（3 个文件） | Linalg → AME Dialect → LLVM IR（5 个文件） | `04_kernel.s` | `04_kernel.o` | 驱动、启动、输出对象 | ELF | AME 操作 / Ztt 指令 |
|---|---|---|---|---|---|---|---|---|
| `pre_split_mixes` N512 / 新版 Buddy | 由发布副本的 `inputs/generate.py` 重新生成（NumPy 2.5.4，张量与归档逐字节相同） | 逐字节相同 | 逐字节相同（`kernel.ame.mlir` 含 13 个 AME 操作） | 逐字节相同 | 逐字节相同 | 逐字节相同 | **逐字节相同**，SHA-256 `9a5b8909…`（BUDDY-002 仿真用的 ELF） | 13 / 13（FP32 计算 2 条） |
| `pre_big_fuse` N512/H4096 / 新版 Buddy | 归档输入的只读副本 | 逐字节相同 | 逐字节相同（`kernel.ame.mlir` 与 `linalg.mlir` 相同，没有 AME 操作） | 逐字节相同 | 逐字节相同 | 逐字节相同（`driver.o` 17,605,760 B） | **逐字节相同**，SHA-256 `b7a7eb40…`（2026-12-26 归档的 ELF） | 0 / 0 |
| `pre_split_mixes` N512 / 旧版 Buddy（对照） | 同第一行 | —（对照目录没有保存这三个文件） | 4 个文件逐字节相同 | —（归档未保存） | 逐字节相同 | 逐字节相同 | **逐字节相同**，SHA-256 `0ac6c497…`（历史 A1/A2 仿真用的 ELF） | 0 / 0 |
| `pre_big_fuse` / 旧版 Buddy（对照，只编译到目标文件） | — | — | 逐字节相同 | — | 逐字节相同 | — | — | 0 / 0 |
| `pre_split_mixes` N512 / 新版 Buddy（第二次运行，只到目标文件） | 同第一行 | 与第一次运行逐字节相同 | 逐字节相同 | 逐字节相同 | 逐字节相同 | — | — | 13 / 13 |

“逐字节相同”指 SHA-256 相等。五次运行合计：57 个阶段文件与归档逐字节相同、5 个只有路径不同、0 个有差异；五次运行记录在各自 `reproduction.json` 里的 83 个文件哈希与磁盘上的实际文件全部一致。唯一的非逐字节项是 `05_kernel.dis`：`llvm-objdump` 输出的第一行是目标文件的本机路径，归档文件开头多一个空行；去掉这两点后逐行相同。归档对照目录是只读的：新版 Buddy 的各阶段产物取自 BUDDY-001 的 `tilelang-tests/new-buddy/`，对象文件和 `pre_split.elf` 取自 BUDDY-002 的 `compile/`，旧版 Buddy 与 `pre_big_fuse` 的用例产物取自 `kernels/*/compile/auto/` 的 2026-12-26 目录。

判定：两个算子都是**完全逐字节一致**（除反汇编文件头的路径），不存在“代码生成结构一致但字节不同”或真实的代码生成差异。

## 5. ELF 检查

| ELF | 大小 | 头 | 入口 | 段 / 节 | 未解析符号 | 内核函数 |
|---|---|---|---|---|---|---|
| `pre_split.elf`（新版 Buddy） | 57,048 B | ELF64、小端、`EXEC`、RISC-V，标志 `0x5, RVC, double-float ABI` | `0x1d32c` = `_start` | 3 个 `LOAD` 段；11 个节（`.text`、`.rodata`、`.data`、`.bss`、`.eh_frame`、`.comment`、`.riscv.attributes`、符号表等）；没有动态段和解释器 | 0 | `mhc_pre_split_mixes_fwd_kernel`：627 条指令，13 条 Ztt（`msettyp`×5、`mls.rm`×3、`mmul.ew`、`madd.ew`、`mss.rm`、`ame.acquire`、`ame.release`） |
| `pre_big_fuse.elf`（新版 Buddy） | 17,607,232 B | 同上 | `0x10d932c` = `_start` | 同上 | 0 | `mhc_pre_big_fuse`：944 条指令，0 条 Ztt |
| `pre_split.elf`（旧版 Buddy，对照） | 56,440 B | 同上 | `0x1d32c` = `_start` | 同上 | 0 | 431 条指令，0 条 Ztt |

静态裸机镜像，使用 `ld.lld` 的默认链接脚本（`-m elf64lriscv -static -e _start --no-relax`），没有自定义链接脚本。与历史 ELF 的结构差异：**无**，三个 ELF 都逐字节相同。没有运行任何 ELF。

## 6. 本轮发现并修复的问题（都在发布副本的集成脚本里）

| 位置 | 问题 | 处理 |
|---|---|---|
| `scripts/build.py` 源码状态检查 | 读取 `git status` 的辅助函数会去掉输出首尾空白，第一行的状态码列错位，把根 `.gitignore` 误判为编译器改动 | 按前两列解析状态码；只放行 `ame-integration/`、根 `README.md`、`.gitignore` |
| `scripts/build.py` | 重写后缺少 `Path` 导入；Buddy 哈希表的一处键名写错 | 修正 |
| `scripts/build.py` 依赖检查 | 只支持 git 检出的子模块；本机的是普通目录副本 | 增加“内容与归档指纹相同”的状态，并区分可选依赖为空的情况 |
| `scripts/build.py` | 只能从源码重建 Buddy | 增加 `register-buddy`：按哈希登记已有工具；增加只读的 `doctor` |
| `scripts/compile.py` 用例检查 | 重新生成的 `manifest.json` 记录的 NumPy 版本不同就被判为不一致 | 其余字段和张量哈希必须相同，NumPy 版本只记录 |
| `scripts/compile.py` 导出进程 | 脚本所在目录会排在模块搜索路径最前 | 用 `-P` 不把脚本目录加入搜索路径 |
| `scripts/compare-runs.py` | 反汇编文件开头的空行被算作差异 | 忽略文件头路径行和开头空行 |

没有修改 TileLang、Buddy、LLVM、gem5 的任何源码，也没有改动算子或编译参数。

## 7. 其它验证

- **输入可重新生成**：`pre_split_mixes` N512 的三个张量用 NumPy 2.5.4 重新生成后与归档逐字节相同。`pre_big_fuse` N512/H4096 的 `gemm_out_mul` 与归档相差最低位（196,608 个元素里 13683 个相同，最大差 1.2e-8），归档用的是 NumPy 2.3.5；本机没有该版本，也没有联网安装，所以这个算子用归档输入的只读副本（已按 manifest 校验）。
- **离线数值检查器**：`scripts/check_outputs.py` 读取归档的 B1 输出日志，得到 `pre` 0、`post` 3、`comb` 0 个与参考逐位不同的元素，超出容限 0 个，与归档结论相同（只读取已有日志，没有仿真）。
- **方案 B**：见 [RELEASE-PLANS.md](RELEASE-PLANS.md)。
- **NVIDIA `cuda.h`**：见 [THIRD-PARTY.md](THIRD-PARTY.md)。

## 8. 没有验证的内容

- 全新 Ubuntu 环境（第三层）：没有在其它机器上从零取得依赖并构建。
- Buddy 从源码构建（`build.py buddy`）：本轮用的是已有工具，这条路径没有实跑；因此 `AME_FLATC` 的检查也没有实际执行。
- 上游文档的前端配置（前端也用 Buddy 发布的 LLVM 包）是否得到相同输出。
- `git submodule update` 路径：本机用目录副本代替，`build.py` 的 git 检出分支只在逻辑上存在，未实际执行。
- `bootstrap-upstream.py` 的联网克隆和 `git am` 路径（见 RELEASE-PLANS.md）。
- 任何 gem5 仿真；新生成的 ELF 与仿真过的 ELF 逐字节相同，但本轮没有运行它们。
- 其它输入规模、其它算子、上游回归测试。

## 9. 第四阶段：方案 B 发布目录的源码恢复验证

目录 `~/ame-compiler-dev-publish`：全新的 Git 仓库（分支 `main`，没有提交、远程和标签，Git 对象库为空）。内容是根 `README.md`、`.gitignore`，以及从方案 A 副本逐字节复制过来的 46 个集成文件（复制后按方案 B 修改了文档和两个脚本）。原研究工程和方案 A 副本没有改动。本轮只验证源码恢复，没有重新构建前端，也没有编译算子或仿真。

### 9.1 恢复脚本的默认模式（产生提交）

命令：`python3 -B ame-integration/scripts/bootstrap-upstream.py --upstream <本机的上游 bare 镜像> --dest <隔离目录>`。

| 项目 | 结果 |
|---|---|
| 基线 | 检出到 `23984e73683976e956a75339c8a0ee0881e18d0f`，tree `9f2d0b00…` 与清单一致 |
| TL-001 | 补丁 SHA-256 一致；得到的提交 `752adf4e889505b6ab6fc3e5504a072589d8da41`，**与原始提交相同** |
| TL-002 | `237be02e5216faba7ad1e067676846976509a734`，**与原始提交相同** |
| TL-003 | `07397f10d96685fac3f2f7b1ae95e8472b155ce1`，**与原始提交相同**，tree `edb23546…` |
| 分支和标签 | `baseline/original`、`feature/wxr-tl001-003`，`baseline-original`、`tl001`、`tl002`、`tl003` 已建立 |
| 工作树 | 干净 |

提交哈希能够相同，是因为原始提交的提交者与作者是同一人、提交时间等于作者时间，而补丁保留了作者、日期和完整提交说明。

### 9.2 在公开上游上复现

从 `https://github.com/RuyiAI-Stack/tilelang-riscv` 按提交哈希只取基线的提交、tree 对象和被补丁修改的文件（稀疏检出），依次应用三个补丁：得到 `07397f10d96685fac3f2f7b1ae95e8472b155ce1`，tree `edb23546…`。也就是说，同事从公开上游取得基线后能得到同一个 TL-003 提交。

### 9.3 与实验所用 TL-003 源码的一致性

- 恢复出的树与方案 A 副本的提交树：1,288 个源码文件的清单和文件模式相同；逐文件 SHA-256 只有 2 个不同，都是方案 A 副本自己的集成改动（根 `README.md` 的入口链接、`.gitignore` 的忽略规则），不属于 TL-001/002/003。
- 三个补丁的文件清单和增删行数与原始提交逐一相同（3、2、2 个文件）。
- 子模块指针相同：`tvm@882a7748`、`TileKernels@36d9e45d`、`TileOPs@67250e81`、`composable_kernel@b38bb492`、`cutlass@b2dd65dc`。
- 把 TVM、TileKernels 的目录副本（与归档指纹相同的两份）放进恢复出的源码树后，`build.py doctor` 通过：提交 `07397f10…`，两个依赖为 `content`，三个可选依赖为 `absent`，两套 LLVM 的指纹一致。

### 9.4 过程中发现并修正的问题

- `git am` 默认会去掉标题开头的 `[TL-001] ` 之类的方括号前缀，第一次尝试得到的提交是 `48891434…`（内容相同，提交说明的标题不同）。改用 `--keep-non-patch` 后与原始提交一致。第二次尝试用错了选项名（`--keep-subject`），没有应用任何补丁。两次尝试的目录保留在验证目录的 `attempt-1`、`attempt-2`。

### 9.5 没有验证的内容

- 脚本经 GitHub 地址的完整克隆和检出（需要下载约 19 MB 的历史和 21.5 MB 的源码，本机访问 GitHub 很慢）；其中克隆之后的三步与 9.2 相同。
- `--submodules` 的联网检出；`--own-identity` 模式；脚本改动后的 `--no-commit` 模式。
- 在恢复出的源码树上重新构建前端：它的 tree 哈希与第 3 节构建所用的源码树相同，本轮按要求没有重做。

## 10. 公开发布验证（2026-12-30）

发布仓库 https://github.com/xinruwang0929/ame-compiler-dev （Public，默认分支 `main`），发布目录 `~/ame-compiler-dev-publish`。

| 步骤 | 结果 |
|---|---|
| 公开发布前的检查 | 50 个待发布文件：没有 Token、私钥、凭据、个人真实邮箱、个人主目录路径、内部地址；没有 `cuda.h`、上游 Git 对象、恢复出的源码、二进制或嵌套仓库 |
| 本地提交 | `cc4b6fc382ad144c0d27dd30366e3641499d3702`，50 个文件（551,749 B），提交者为仓库所有者的 GitHub noreply 身份，只写在仓库的本地配置里 |
| 创建仓库并推送 | `gh repo create … --public`（不初始化 README、许可证、`.gitignore`）；推送 `main` 后远程读回的提交哈希与本地相同 |
| GitHub 上的内容 | 默认分支 `main`，可见性 PUBLIC；`main` 上的 50 个文件与本地提交的路径清单相同，没有 gitlink；三个补丁经匿名下载后 SHA-256 与本地相同；GitHub 识别到 `README.md`（blob 哈希与本地相同）和自定义 `LICENSE`（显示为 Other） |
| 匿名克隆 | 在全新的临时目录里，禁用凭据帮助程序、清空全局和系统 git 配置、不指向任何 gh 配置，用 `git clone https://github.com/xinruwang0929/ame-compiler-dev.git` 克隆成功：同一个提交，50 个文件。另一个不经代理的匿名 API 请求也报告 `visibility=public` |
| 公开上游恢复 | 在匿名克隆出来的工程里执行 `bootstrap-upstream.py --dest … --submodules`（默认上游地址），退出码 0，用时 228 秒：`tl003` = `07397f10d96685fac3f2f7b1ae95e8472b155ce1`，tree `edb23546…`，分支和标签与第 9 节相同 |
| 子模块 | `3rdparty/tvm` 检出在 `882a7748…`、`3rdparty/TileKernels` 检出在 `36d9e45d…`，`build.py doctor` 对两者报告 `git`；TVM 的嵌套子模块也全部检出 |
| 内容核对 | 两个官方算子文件的 SHA-256 与记录相同；被补丁修改的 5 个文件与原始 TL-003 提交逐字节相同；`TileKernels` 的 127 个文件与归档所用副本内容相同 |

需要说明的三点：

1. **网络**：验证时这台机器直连 `github.com` 的 443 端口超时，`api.github.com` 可以直连，因此验证过程中使用了本地网络代理改善 GitHub 访问稳定性。代理不属于编译器工具链依赖，使用者可以根据自身网络环境选择是否配置。当时所有经过 GitHub 的命令都只在单条命令里临时使用代理（`HTTPS_PROXY`、`git -c http.proxy=…`），没有修改全局网络或 git 配置，SSL/TLS 证书校验保持开启。匿名是指不使用任何 GitHub 账号凭据；网络路径仍然经过这个代理。不经代理的匿名访问只验证了 `api.github.com` 这一项。
2. **公开检出的 TVM 与归档所用副本的差别**：归档实验用的 `3rdparty/tvm` 目录副本与固定提交 `882a7748…` 的文件清单一一对应（不含三个在归档里为空的嵌套子模块 `cutlass`、`cutlass_fpA_intB_gemm`、`libflash_attn`），但有 **54 个文件只差换行符**（`zlib/contrib/dotzlib/` 的 53 个文件和一个 `dlpack` 文档，归档副本是 LF、提交里是 CRLF），都与 Linux 下的编译无关。用 `--submodules` 做的完整检出另外包含这三个嵌套子模块，并且保留了可执行位。所以 `versions.yaml` 里的内容指纹只适用于归档布局的目录副本（`build.py` 的 `content` 状态）；git 检出按提交哈希核对（`git` 状态）。
3. **没有验证的内容**：在公开克隆并完整检出的源码树上重新构建前端和编译算子（第 3–5 节的独立构建用的是归档布局的目录副本，tree 哈希相同，但依赖目录多了三个嵌套子模块）；不经代理的完整克隆；全新机器。实验结果（gem5）没有重新仿真。

## 11. LLVM-REPRO-001：工具链的公开来源与安装内容（2026-12-30）

目的：确定两套 LLVM 和 guest 链接器的公开来源，确认归档所用的安装就是官方发行包，并让其他开发者能从公开地址取得同样的工具链。范围是下载、解压、逐文件比对和轻量测试：没有重建 LLVM 或 LLD，没有重新构建前端或 Buddy（各阶段用的是哪一套工具链，取自第 3–5 节留下的构建和编译记录），没有运行 gem5。环境仍是原来那台 Ubuntu 24.04 x86_64（WSL）机器：Python 3.12.3、CMake 3.28.3、Ninja 1.11.1、G++ 13.3.0、系统 libzstd 1.5.5。操作脚本和取得命令见 [LLVM-TOOLCHAINS.md](LLVM-TOOLCHAINS.md)。

### 11.1 来源

| 工具链 | 官方发布 | 资产（字节数） | SHA-256 | 发布提交 → 它记录的 `llvm` 子模块指针 |
|---|---|---|---|---|
| 前端 | buddy-compiler/buddy-mlir `release/v0.1.0`，2026-10-15 发布 | `llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.gz`（1,609,674,670） | `fe7a9f3dde466decbfa50fc8f89494dcfc401b31826f8a8b513562aa37edaabd` | `2860a0e135966387e22c48e61105c99a824ef7fe` → `3845a20590afedfbece4d000f97a6cfbbea3bf43` |
| 后端 | buddy-compiler/buddy-mlir `release/v0.1.11`，2026-12-07 发布 | `llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.zst`（954,208,238） | `1fe28f9b7286e37b972e804916f705705a5f0a329c10036bab21fd7cbde76657` | `a10fd4d4be34a49c89d5cbf52f158c7284cbac0d` → `163d6a753b583aa6b216cd54da198e2769d249c6` |
| guest 链接器 | OpenXiangShan/AME_llvm 的 `ztt-v0.6-dev` 分支，提交 `22c930a6825636cfeb0c3db676d3cf8b57375cfa`（AME_gem5 `6677b2c8…` 的子模块） | `ame_toolchain.tar.gz`，两个分片合并后 116,680,812 | `b789a3addd548e3820d94704f21193f64a6ce8a0d8496bc9f075181a37cf9882` | 不含 LLVM 源码 |

- **两个资产都还在官方 Release 里。** GitHub API 返回的大小和 `digest` 与上表相同。
- **前端的历史记录链。** 本机留存的 `sources.json`（2026-11-09）记有同一个地址、字节数和 SHA-256；`prepare_toolchain.sh` 用 `sha256sum --check` 校验后 `tar -xzf` 到安装目录并留下 `.extracted-ok`；`toolchain.log` 和 `finish_build.log` 记录了校验 `OK` 和 CMake 使用该目录；上游 TileLang-RISCV 的 CI 工作流使用同一个资产和 SHA-256。
- **原始压缩包已不在本机**（Windows 和 WSL 两侧都找过），所以从官方地址重新下载：1.5 GiB，下载前磁盘可用 868 GB，经本机现成的代理（见第 10 节），证书校验开启。后端复用本机已有、哈希相同的压缩包，没有重复下载。
- **源码指针是发布记录，不是从二进制读出的。** 两个包的 `include/llvm/Support/VCSRevision.h` 都没有定义 `LLVM_REVISION`、`LLVM_REPOSITORY`。
- **新版 Buddy 的指针与实际使用的包不同。** `5081aad1…` 记录的子模块指针是 `b6987179…`，比 `163d6a75…` 多一个 BDLAME 提交（BUDDY-001 保存的差异清单有 27 个文件，不含 `mlir/`）。实验没有用它：新旧 Buddy 的 `CMakeCache.txt` 里 `LLVM_DIR`、`MLIR_DIR` 都是 v0.1.11 的安装，两版的 `buddy-llc`、`buddy-translate` 逐字节相同。两版 Buddy 都没有 `patches/llvm`，发布时没有给 LLVM 另打补丁。

### 11.2 安装内容比对

官方包用 `scripts/fetch_llvm.py install` 解压到独立目录 `~/ame-llvm-repro/`（解压前核对压缩包的大小和 SHA-256，解压后核对条目数量和样本文件指纹），再用 `fetch_llvm.py compare` 与现用安装比对：逐个普通文件计算 SHA-256，逐个符号链接比较目标，另列缺失、额外、类型、可执行位和修改时间。每个角色各做两次，结果相同：一次与新解压的目录比，一次不解压、直接流式读取压缩包比。

| | 前端（release/v0.1.0） | 后端（release/v0.1.11） |
|---|---|---|
| 官方包的条目 | 7,353 个文件、36 个符号链接、990 个目录；文件内容合计 5,303,629,334 字节 | 7,297 个文件、39 个符号链接、979 个目录；6,166,697,209 字节 |
| 普通文件 | 7,353 个全部相同 | 7,297 个全部相同 |
| 符号链接的目标 | 36 个全部相同 | 39 个全部相同 |
| 缺失 / 额外 / 类型不同 / 可执行位不同 / 修改时间不同 | 0 / 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 / 0 |
| 单独列出的本地标记 | `.extracted-ok`（0 字节） | 无 |
| `llvm-config` | 24.0.0git，`RISCV X86`，`--prefix` 等于所在目录 | 24.0.0git，`RISCV NVPTX AMDGPU X86`，`--prefix` 等于所在目录 |
| versions.yaml 的样本文件指纹 | 9 个一致 | 11 个一致 |

结论：现用的两个安装目录就是官方发行包的原样解压，没有本地修改；前端目录多一个空的安装标记。因为逐文件一致，没有再做 39 分钟的前端重建。

### 11.3 两套包的差异

- `llvm-mc -mattr=help`：后端列出 `xame`、`xame-gem5`、`zames`、`zmasync`，前端没有这些特性。
- 汇编测试用的是归档汇编里的 `ame.acquire`、`msettyp`、`mls.rm`、`mss.rm`、`mmul.ew`、`madd.ew`。后端的 `llvm-mc` 对六条都给出编码；前端的 `llvm-mc` 报 `'+xame' is not a recognized feature`，六条都是 `unrecognized instruction mnemonic`。
- `LLVMConfig.cmake` 导出的 66 个变量名称相同，只有 `LLVM_TARGETS_TO_BUILD` 和 `LLVM_AVAILABLE_LIBS`（122 个对 132 个，后端多 10 个 AMDGPU/NVPTX 库）不同。152 个同名工具里只有 9 个逐字节相同。其余差异见 [LLVM-TOOLCHAINS.md](LLVM-TOOLCHAINS.md) 第 3 节。

### 11.4 最小 CMake 与编译链接测试

| 测试（环境里清掉 `LLVM_DIR`、`MLIR_DIR`、`CMAKE_PREFIX_PATH`、`LD_LIBRARY_PATH` 等，只给 `CMAKE_PREFIX_PATH`） | 前端包的新解压目录 | 后端包的新解压目录 |
|---|---|---|
| `find_package(LLVM)`、`find_package(MLIR)` | 通过，`LLVM_DIR`、`MLIR_DIR` 都在该目录下 | 同 |
| 编译并静态链接一个最小 MLIR C++ 程序（与 TileLang 相同的 7 个 MLIR 组件，`-fno-rtti -fno-exceptions`） | 通过，5 秒 | 通过，4 秒 |
| 运行 | 打印 MLIR 模块和 `MLIR_MINIMAL_OK` | 输出相同 |
| 动态依赖 | 只有 libstdc++、libm、libgcc_s、libc | 同 |

RISC-V 一侧用后端包和 guest 链接器：`clang --target=riscv64-unknown-linux-gnu -march=rv64gc -mabi=lp64d` 编译一个 C 函数；`llvm-mc -mattr=+m,+a,+f,+d,+c,+xame,+xame-gem5` 汇编含上面六条 Ztt 指令的 `_start`；`ld.lld`（LLD 21.0.0）以 `-m elf64lriscv -static -e _start --no-relax` 链接成 ELF64 RISC-V `EXEC`；后端包的 `llvm-objdump -d --mattr=+xame,+xame-gem5` 反汇编出这六条指令。对照：前端的 `llvm-mc` 对同一文件报 6 个错误；v0.1.11 包里的 LLD 24.0.0 也能链接，但得到的 ELF 与 LLD 21 的不同（SHA-256 前缀 `7dd0dc87…` 对 `e83d79b6…`）。没有运行任何 ELF。

TileLang 的 CMake 配置：`build.py frontend --configure-only`，`AME_FRONTEND_LLVM` 指向新解压的官方目录，源码是 TL-003（`07397f10…`，tree `edb23546…`，依赖是第 3 节同样的目录副本），环境是清空的。CMake 日志报告 `Using LLVM/MLIR toolchain for riscv:` 就是该目录；`CMakeCache.txt` 的 `LLVM_DIR`、`MLIR_DIR`、`TILELANG_RISCV_LLVM_ROOT` 都在它下面，`TILELANG_RISCV_MLIR_MODE=ON`。配置用时 1 秒，没有编译；配置前后源码树没有变化。

### 11.5 各编译阶段实际使用的工具链

取自第 3–5 节的运行日志、`reproduction.json`、`environment.json` 和 `frontend-deps.txt`，没有重新编译。

| 阶段 | 记录里实际使用的 | 来自 |
|---|---|---|
| TileLang 构建 | 651 个目标文件里只有 `src/target/codegen_riscv.cc.o` 包含前端 LLVM 的头文件（262 处）；没有任何目标文件依赖后端 LLVM 的安装 | `AME_FRONTEND_LLVM` |
| 导出（`export_tilelang.py`） | Python 进程加载本次构建的 `libtilelang.so`、`libtvm.so` 和 Cython 运行库，没有加载任何 LLVM、MLIR 或 Buddy 的动态库 | `AME_PYTHON`、`AME_FRONTEND_BUILD` |
| `buddy-opt`（4 次）、`buddy-translate`、`buddy-llc`（2 次） | `.ame-work/buddy-{old,fp}/prefix/bin/` | 登记的 Buddy 前缀，构建时链接的是 v0.1.11 的库 |
| 驱动的 `clang`、`llvm-mc`（2 次） | `toolchain/llvm-0.1.11/bin/` | `AME_ZTT_LLVM` |
| `llvm-objdump` | 同上 | `AME_ZTT_LLVM` |
| `ld.lld` | `AME_gem5/toolchain/install/bin/ld.lld`（LLD 21.0.0，SHA-256 与归档相同） | `AME_LD_LLD` |

`compile.py` 给导出子进程设置的 `TILELANG_RISCV_LLVM_ROOT` 是后端工具根，供 TileLang 自己查找外部工具；它与构建时传给 CMake 的前端包不是同一个值。

### 11.6 guest 链接器

- 本机 `toolchain/AME_llvm/` 里的 `ame_toolchain.sha256` 和两个分片，`git hash-object` 的结果与公开仓库 `22c930a6…` 的树相同（`c6e296aa…`、`b9c2c8d7…`、`cff2123c…`）；`sha256sum -c` 三项通过。
- 合并后的 `ame_toolchain.tar.gz` 是 116,680,812 字节，SHA-256 `b789a3ad…9882`，与校验和文件相同。它不在 Git 树里，是安装脚本拼接出来的。
- 包内的 `bin/ld.lld`（116,536,952 字节）与现用 `ld.lld` 的 SHA-256 相同（`1defc068…be16`），版本是 LLD 21.0.0；安装目录的 `.ame_toolchain_mode` 为 `packaged`。
- 它的 LLVM 源码提交没有确定：预编译包不含源码，`clang --version` 只报 `21.0.0git`。AME_llvm 的另一个分支 `ztt-v0.6`（`21f8826a…`，2026-12-10）发布的是针对上游 LLVM `b010a18d…` 的 3 个补丁，时间晚于预编译包；AME_gem5 的 `build_toolchain.sh --src` 与该分支的目录结构也不一致。源码重建没有验证。

### 11.7 环境检查脚本

`scripts/check_toolchains.py` 在下面几种环境里的结果：

| 场景 | 结果 |
|---|---|
| 归档所用的三个工具链，环境干净 | PASS 6、INFO 1、WARN 0、FAIL 0，退出码 0 |
| 新解压的两个官方目录加同一个链接器 | 同上 |
| `AME_FRONTEND_LLVM` 指向后端 LLVM | FAIL（`bin/llvm-config` 指纹不同），退出码 1 |
| `AME_ZTT_LLVM` 指向前端 LLVM | FAIL，退出码 1 |
| `AME_LD_LLD` 用 v0.1.11 包里的 LLD 24 | WARN，默认退出码 0，`--strict` 时退出码 1 |
| `PATH`、`LLVM_DIR`、`MLIR_DIR`、`CMAKE_PREFIX_PATH`、`LD_LIBRARY_PATH`、`PYTHONPATH`、`TILELANG_RISCV_LLVM_ROOT`、`CC` 等变量里混入工具链 | WARN 11，默认退出码 0，`--strict` 时退出码 1 |
| 三个变量都不设 | FAIL 2、WARN 1，退出码 1 |

### 11.8 没有验证的内容

- 从源码重建两个 LLVM 包或 LLD。`toolchains.lock.json` 里的构建参数是发布仓库 `scripts/release.sh` 的记录，不是本地重建的结果。
- 全新机器上从零取得全部依赖、构建前端和两版 Buddy、编译两个算子的完整流程。本轮的下载、解压、配置和最小测试都在原机器上完成。
- 用新解压的官方前端目录重新构建前端（39 分钟）：因为它与现用安装逐文件相同而省略。
- [LLVM-TOOLCHAINS.md](LLVM-TOOLCHAINS.md) 第 4 节取得 LLD 的克隆命令：本轮用的是本机已有、经校验的安装。
- Buddy 的源码构建路径；任何 ELF 的运行和 gem5 仿真。
