# LLVM、链接器和 gem5 身份核对

本页记录实际使用的依赖，不把相同的版本显示字符串当作同一安装包。源码身份和样本文件的完整 SHA256 在 [versions.yaml](../versions.yaml)。本页将本机物理安装根表示成可配置变量，不要求同事采用相同路径。

## LLVM/MLIR 对照

2026-12-30 更新：两套 LLVM 的公开来源、安装内容比对、取得命令和逐项差异见 [LLVM-TOOLCHAINS.md](LLVM-TOOLCHAINS.md)，实测记录见 [VALIDATION.md](VALIDATION.md) 第 11 节。下表记录归档实验实际使用的三个安装；本页把本机物理安装根表示成可配置变量，不要求同事采用相同路径。

| 使用组件 | 应指向的安装根 | 显示版本 / 发布记录的源码指针 | 来源与构建特征 | 是否相同、能否共用 |
|---|---|---|---|---|
| TileLang 前端 C++/MLIR | `AME_FRONTEND_LLVM`；实测 `llvm-config --prefix` 等于其物理安装根 | LLVM / clang / llc / opt / mlir-opt 均 `24.0.0git`；Buddy `release/v0.1.0` 的发布提交 `2860a0e1…` 记录的 llvm 子模块指针 `3845a20590afedfbece4d000f97a6cfbbea3bf43` | 官方资产 `llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.gz`（SHA-256 `fe7a9f3dde466decbfa50fc8f89494dcfc401b31826f8a8b513562aa37edaabd`）。`llvm-config` 和 LLVMConfig.cmake 一致：Release、静态、assertions OFF、RISCV/X86；EH/RTTI OFF；发布脚本启用 MLIR Python。归档所用安装与官方包逐文件相同，只多一个空的 `.extracted-ok`。原研究工程归档的前端构建目录里，`CMakeCache.txt` 的 `TILELANG_RISCV_LLVM_ROOT`、`LLVM_DIR`、`MLIR_DIR` 均指向此包，`build.ninja` 用它的头文件和 `libMLIR*.a`；发布副本上的独立构建解析到同一安装根（[VALIDATION.md](VALIDATION.md)）。产物 `libtilelang.so` 链接本次 TVM，不动态装载另一套 LLVM。 | 与下行是 Buddy 的两个不同发布包：源码指针、构建 targets、工具和库都不同，不是只移动目录。前端包不识别 `+xame`，不能换给后端。 |
| 新、旧 Buddy 以及 guest 的 `clang`、`llvm-mc`、`llvm-objdump` | `AME_ZTT_LLVM`；上游 Buddy `release/v0.1.11` 的 LLVM 包，路径已解析并与 `llvm-config --prefix` 对齐 | 同样 `24.0.0git`；发布记录的源码指针 **`163d6a753b583aa6b216cd54da198e2769d249c6`**（发布记录 + 旧 Buddy gitlink + BUDDY-001 构建归档）；新版声明 gitlink `b6987179e57e3421f3d916ac6303cc691255c129`，未检出、未用于实验 | 官方资产 `llvm-24.0.0git-cp312-abi3-manylinux_2_28_x86_64.tar.zst`（SHA-256 `1fe28f9b7286e37b972e804916f705705a5f0a329c10036bab21fd7cbde76657`）。Release、静态、assertions OFF、RISCV/NVPTX/AMDGPU/X86；EH/RTTI OFF；含 lld。归档所用安装与官方包逐文件相同。两套 Buddy 的 `LLVM_DIR`、`MLIR_DIR` 和链接参数指向**同一**套包。Buddy 构建也传 `LLVM_ENABLE_ASSERTIONS=ON`，不改变已存在的 LLVM 库。Ztt 指令由 `buddy-llc` 生成。 | 旧 Buddy、新 Buddy 的实际 LLVM 依赖和独立 guest 工具均共用这一安装。**不能据此把它换给 TileLang 前端**：这样构建的前端是否产生相同输出未验证。 |
| 最终 guest 静态链接 | `AME_LD_LLD` 指向单个已核实的链接器文件 | **LLD 21.0.0**，同安装中的 clang 为 `21.0.0git`。二进制来自公开仓库 OpenXiangShan/AME_llvm 提交 `22c930a6825636cfeb0c3db676d3cf8b57375cfa` 的预编译包，包内文件与归档所用文件的 SHA-256 相同；它的 LLVM 源码提交未确定 | 归档命令使用 `-m elf64lriscv -static -e _start --no-relax`；包由 AME_gem5 的脚本校验 SHA-256 后解压到 `toolchain/install`。此安装没有 llvm-config、llc、opt 或 mlir-opt。 | **与 24.0.0git 的两套 LLVM 不同**；不能把 Buddy 包内 LLD 24.0.0 当成原链接器。 |

两个 LLVM 包的 `include/llvm/Support/VCSRevision.h` 都没有记录 revision，工具 `--version` 也没有源 SHA：表里的源码指针来自发布仓库的记录，精确复现以官方资产的 SHA-256 为准。两套 CMake 配置指向包的配置目录，未见现场指定独立 `LLVM_CONFIG` 去覆盖这些路径。`readelf -d` 和链接命令共同确认本轮关心的前端/后端是静态 LLVM/MLIR 依赖，不应从主机库路径推断其 LLVM 版本。典型 SHA256 前缀（前端 → Buddy 包）：`llvm-config` `0057523531d5` → `41a4c531888d`，clang `abef6e35b784` → `e3716e6a68c7`，`libMLIRIR.a` `40c3675ec0a4` → `c0122a916d2e`。

上游 TileLang-RISCV 的做法是前端也使用 Buddy 发布的 LLVM/MLIR 包：它的 CI 工作流 `ci-buddy-mlir.yml` 用的正是 `release/v0.1.0` 的这个资产和 SHA-256，与归档实验的前端包相同。用 `release/v0.1.11` 的包构建前端是否产生相同的 MLIR **没有验证**，本发布按归档实验的配置记录。

## gem5（只保留历史结果）

官方上游 [OpenXiangShan/AME_gem5](https://github.com/OpenXiangShan/AME_gem5)，原工作副本的 `origin` 对应此地址；当前 `ztt-v0.6-dev` 的 **`6677b2c8f6e76363050427009d47c5481f9e53bf`** 干净。Ztt **v0.6**。BUDDY-002 的两个实际运行记录与当前对应现存二进制逐字节哈希一致：

| 模式 | 源码基础与附加差异 | 实测二进制 SHA256 前缀 |
|---|---|---|
| Atomic / `BaseAtomicSimpleCPU` | 干净 `6677b2c…`（归档构建来源）；本地仓库仍为该 SHA，未发现工作树修改。不是重新构建所得的独立等价证明。 | `f6093eda3ccfad8f` |
| Timing / `BaseTimingSimpleCPU` | 同一基础提交另加本地差异：`src/cpu/simple/timing.cc`、`src/cpu/simple/timing.hh`、`src/cpu/translation.hh` 修改了请求分片与完成处理；单独的历史二进制，不是 clean checkout 的普通 Timing 构建。原确切构建命令未归档。补丁仅作哈希标识，不分发。 | `521f41094ff5b3d0` |

结果仅适用 `pre_split_mixes` N512 的已记录 kernel ROI。该实验使用了同一冻结前端和不同 Buddy；旧版结果复用历史。其它输入、算子或真实硬件不据此推断。不需要模拟器或其配置来阅读结果、编译或生成 ELF。没有在此发布 gem5、其源码、二进制、补丁、仿真配置、原始 Trace 或原始日志。
