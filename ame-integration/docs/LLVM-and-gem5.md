# LLVM、链接器和 gem5 身份核对

本页记录实际使用的依赖，不把相同的版本显示字符串当作同一安装包。源码身份和样本文件的完整 SHA256 在 [versions.yaml](../versions.yaml)。本页将本机物理安装根表示成可配置变量，不要求同事采用相同路径。

## LLVM/MLIR 对照

| 使用组件 | 应指向的安装根 | 显示版本 / 源码 SHA | 构建特征及证据 | 是否相同、能否共用 |
|---|---|---|---|---|
| TileLang 前端 C++/MLIR | `AME_FRONTEND_LLVM`；实测独立前端开发包，`llvm-config --prefix` 等于其物理安装根 | LLVM / clang / llc / opt / mlir-opt 均 `24.0.0git`；**源码 SHA 未能确定** | `llvm-config` 和 LLVMConfig 一致：Release、静态、assertions OFF、RISCV/X86；EH/RTTI OFF、MLIR Python ON。原研究工程归档的前端构建目录里，`CMakeCache.txt` 的 `TILELANG_RISCV_LLVM_ROOT`、`LLVM_DIR`、`MLIR_DIR` 均指向此包，`build.ninja` 用它的头文件和 `libMLIR*.a`；本轮在发布副本上的独立构建解析到同一安装根（[VALIDATION.md](VALIDATION.md)）。产物 `libtilelang.so` 链接本次 TVM，不动态装载另一套 LLVM。 | 与下行**配置、二进制和库均不同**，不是只移动目录；**E：不能确定源是相同 commit 的另一构建（B）还是不同 commit（C）**。没有共用验证。 |
| 新、旧 Buddy 以及 guest 的 `clang`、`llvm-mc`、`llvm-objdump` | `AME_ZTT_LLVM`；上游 Buddy `release/v0.1.11` 的 LLVM 包，路径已解析并与 `llvm-config --prefix` 对齐 | 同样 `24.0.0git`；实际来源 **`163d6a753b583aa6b216cd54da198e2769d249c6`**（发布记录 + 旧 Buddy gitlink + BUDDY-001 构建归档）；新版声明 gitlink `b6987179e57e3421f3d916ac6303cc691255c129` 未检出、未用于实验 | Release、静态、assertions OFF、RISCV/NVPTX/AMDGPU/X86；EH/RTTI OFF、MLIR Python ON。两套 Buddy 的 `LLVM_DIR`、`MLIR_DIR` 和链接参数指向**同一**套包。Buddy 构建也传 `LLVM_ENABLE_ASSERTIONS=ON`，不改变已存在的 LLVM 库。Ztt 指令由 `buddy-llc` 生成。 | 旧 Buddy、新 Buddy 的实际 LLVM 依赖和独立 guest 工具均共用这一安装。**不能据此把它换给 TileLang 前端**。 |
| 最终 guest 静态链接 | `AME_LD_LLD` 指向单个已核实的链接器文件 | **LLD 21.0.0**，同安装中的 clang 为 `21.0.0git`；当前 `ld.lld` 的准确编译源码 SHA 未独立验证 | 归档命令使用 `-m elf64lriscv -static -e _start --no-relax`；关联工具链 gitlink `OpenXiangShan/AME_llvm@22c930a6825636cfeb0c3db676d3cf8b57375cfa`，不是对此二进制来源的完整构建证明。此安装没有 llvm-config、llc、opt 或 mlir-opt。 | **D：与 24.0.0git 的两套 LLVM 不同**；不能把 Buddy 包内 LLD 24.0.0 当成原链接器。 |

两套 24.0.0git 的 `llvm-config --version/--prefix/--cmakedir/--build-mode/--assertion-mode/--shared-mode/--targets-built`、`clang/llc/opt/mlir-opt --version` 均现场核对；头文件 `llvm/Support/VCSRevision.h` 均未记录 revision，工具 `--version` 亦无源 SHA。已比对 `LLVMConfig.cmake`、`MLIRConfig.cmake`、`llvm/Config/llvm-config.h`、`libLLVMCore.a`、`libMLIRIR.a`、各工具二进制。两套 CMake 配置指向包的配置目录，未见现场指定独立 `LLVM_CONFIG` 去覆盖这些路径。`readelf -d` 和链接命令共同确认本轮关心的前端/后端是静态 LLVM/MLIR 依赖，不应从主机库路径推断其 LLVM 版本。原归档对 LLVM 发布包的证据比前端开发包的证据完整。典型 SHA256 前缀（前端 → Buddy 包）：`llvm-config` `0057523531d5` → `41a4c531888d`，clang `abef6e35b784` → `e3716e6a68c7`，`libMLIRIR.a` `40c3675ec0a4` → `c0122a916d2e`。

官方 LLVM 资产的下载 URL 来自本地留存的 Buddy 发布元数据；已经逐字节核对本地 tar.zst 与发布 SHA256，**本次没有访问下载地址、安装或重建**。前端开发包目前只有现有产物的指纹，没有核实的公开下载地址或足以精确重建的源码 SHA；需要同事从获准来源取得同一开发包，或以后单独审批替代验证。不要凭包目录名、`24.0.0git` 或相同的 VCSRevision 空宏统一依赖。最终链接器也独立锁定；只复现到汇编/目标文件不需要它。

上游 TileLang-RISCV 的文档（`docs/get_started/BuildOnSG2044.md`）给出的做法是前端也使用 Buddy 发布的 LLVM/MLIR 包。归档实验的前端用的是另一套 RISCV/X86 开发包；按上游文档做法构建出的前端是否产生相同的 MLIR **没有验证**，本发布按归档实验的配置记录。

## gem5（只保留历史结果）

官方上游 [OpenXiangShan/AME_gem5](https://github.com/OpenXiangShan/AME_gem5)，原工作副本的 `origin` 对应此地址；当前 `ztt-v0.6-dev` 的 **`6677b2c8f6e76363050427009d47c5481f9e53bf`** 干净。Ztt **v0.6**。BUDDY-002 的两个实际运行记录与当前对应现存二进制逐字节哈希一致：

| 模式 | 源码基础与附加差异 | 实测二进制 SHA256 前缀 |
|---|---|---|
| Atomic / `BaseAtomicSimpleCPU` | 干净 `6677b2c…`（归档构建来源）；本地仓库仍为该 SHA，未发现工作树修改。不是重新构建所得的独立等价证明。 | `f6093eda3ccfad8f` |
| Timing / `BaseTimingSimpleCPU` | 同一基础提交另加本地差异：`src/cpu/simple/timing.cc`、`src/cpu/simple/timing.hh`、`src/cpu/translation.hh` 修改了请求分片与完成处理；单独的历史二进制，不是 clean checkout 的普通 Timing 构建。原确切构建命令未归档。补丁仅作哈希标识，不分发。 | `521f41094ff5b3d0` |

结果仅适用 `pre_split_mixes` N512 的已记录 kernel ROI。该实验使用了同一冻结前端和不同 Buddy；旧版结果复用历史。其它输入、算子或真实硬件不据此推断。不需要模拟器或其配置来阅读结果、编译或生成 ELF。没有在此发布 gem5、其源码、二进制、补丁、仿真配置、原始 Trace 或原始日志。
