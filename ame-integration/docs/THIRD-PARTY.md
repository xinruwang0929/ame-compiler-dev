# 许可证、来源和发布门槛

本页区分三类结论：**已确认允许共享**（许可文本明确）、**已确认存在限制**（许可条款明确不允许或未授权）、**现有证据不足**（条款有歧义或适用版本不确定）。核对日期 2026-12-30；引用的公开页面快照保存在发布验证目录，来源地址列在文末。

## 1. 上游仓库自带的许可

- 上游仓库的 [LICENSE](https://github.com/RuyiAI-Stack/tilelang-riscv/blob/23984e73683976e956a75339c8a0ee0881e18d0f/LICENSE)（MIT，含上游注明的与 Microsoft 的协作条款）、[THIRDPARTYNOTICES.txt](https://github.com/RuyiAI-Stack/tilelang-riscv/blob/23984e73683976e956a75339c8a0ee0881e18d0f/THIRDPARTYNOTICES.txt) 和源码中的版权声明、贡献记录属于上游，随恢复出的源码保留，本仓库不复制它们。上游 `RuyiAI-Stack/tilelang-riscv` 在基线提交 `23984e73…` 的 LICENSE 已与公开仓库逐字节核对相同。
- 依赖项目各守其许可：TileKernels 为 MIT，Buddy-MLIR 为 Apache-2.0，TVM/TVM FFI 保留 Apache-2.0 及适用 NOTICE，LLVM 保留 Apache-2.0 with LLVM Exceptions 及组件通知。版本定位见 [versions.yaml](../versions.yaml)。根 MIT 文本不自动覆盖另行取得的第三方文件；集成目录里由本研究新写的脚本和文档也未另行声明许可，发布前由仓库所有者确定。
- `scripts/export_tilelang.py`、`inputs/` 中的生成器/用例和 `kernels/` 中的 guest 驱动/启动汇编源自本研究的已有编译入口和素材，保留原代码。`scripts/ame_ops.py` 复用原静态计数口径。`patches/` 是本研究自己的三次前端修改（作者为仓库所有者），不包含上游或第三方的完整文件。

## 2. NVIDIA 来源的文件：逐个核对

对 7 个本地 ref 可达的全部 9,262 个源码 blob 做了内容扫描（文件头 8 KiB 内同时出现 NVIDIA 与版权/专有/保密字样），与 NVIDIA 相关的共 9 个历史 blob，分两组。

### 2.1 带 NVIDIA 专有声明、文件内没有宽松许可文本：CUDA 驱动头文件 `cuda.h`（5 个历史版本，同一个文件）

| 项目 | 内容 |
|---|---|
| 当前路径 / 文件名 / 大小 | `src/target/stubs/vendor/cuda.h`，1,051,509 字节，blob `534831f2…`；在全部 7 个 ref（基线、tl001–tl003、三个分支）中都存在 |
| 仅存在于历史的前身 | `src/target/cuda.h` 的 4 个版本：`8c38a6ac…`（1,048,541 B）、`04f875cf…`（1,051,236 B）、`010a1a22…`（1,051,233 B）、`a9dfb13a…`（1,051,237 B） |
| 首次引入 | `57ab687cf7c97f040386c4d473d325b4a1731914`（2025-01-11，上游 “[Initialization] Migration of Codebase from Dev Branch into Main (#10)”），路径 `src/target/cuda.h` |
| 其后的修改 | `fa51185717f59c656df22e110427f53df29051b2`（#13，2025-01-11）、`f2e99180d54cf24559998281614296ddcfdf3000`（#247，2025-03-20）、`5683e6a6804ca13cbecb93dd8c182eb0fd8a479c`（#1044，2025-10-22） |
| 最后修改 | `cfbc49b8434284a7e01af7e16aa83343999888f0`（2026-01-06，上游 “[Enhancement] Allow `import tilelang` on CPU-only machines without CUDA libraries (#1481)”）：移到 `stubs/vendor/` 并加入包含保护（第 50–54 行） |
| 原始来源 | NVIDIA CUDA 驱动 API 头文件 `cuda.h`，CUDA Toolkit **12.4**（文件内 `#define CUDA_VERSION 12040`）。随上游仓库进入本历史，不是本研究取得的 |
| 文件内声明 | “Copyright 1993-2023 NVIDIA Corporation. All rights reserved.”；“NOTICE TO LICENSEE … PROPRIETARY and CONFIDENTIAL to NVIDIA … reproduction or disclosure of the Licensed Deliverables to any third party without the express written consent of NVIDIA is prohibited.” 文件内没有 MIT/Apache/BSD 一类许可文本 |
| 许可依据 | NVIDIA CUDA Toolkit EULA（下表）。上游 LICENSE 不覆盖它 |
| 是否被 TL-001/002/003 修改 | **否**。`git log 23984e73..07397f10 -- src/target/cuda.h src/target/stubs src/tl_templates/cuda` 为空；三次修改只涉及 5 个文件 |
| 是否参与 RISC-V 前端构建 | **参与（仅编译期的类型声明）**。`src/op/builtin.cc`、`src/op/utils.h`、`src/runtime/runtime.cc` 无条件包含 `../target/stubs/cuda.h`，后者包含 `vendor/cuda.h` 以取得 CUresult 等驱动 API 类型。它不进入 RISC-V 目标代码，运行 RISC-V 编译流程时也不调用 CUDA；但**从源码构建 libtilelang 时需要这个头文件**。本轮独立构建的实际依赖记录见 [VALIDATION.md](VALIDATION.md) |
| 能否由同事从外部取得 | **能**：上游公开仓库同一基线提交含有一致的文件；它不是本研究独有 |

| 许可文本 | `cuda.h` 是否在可分发清单里 | 结论 |
|---|---|---|
| CUDA Toolkit **12.4** EULA（与文件版本对应；归档页 “Last updated: January 12, 2024”） | Attachment A 可随应用分发的头文件只列 `nvrtc.h`、`cuda_occupancy.h`、`cuda_fp16.h`/`.hpp`、`cufile.h`，**没有 `cuda.h`**。1.1.1 只授权分发“本协议标明可分发的部分，以目标代码形式并入应用”；1.2：“Except as expressly provided in this Agreement, you may not copy … distribute … any portion of the SDK” | **已确认存在限制**（按 12.4 条款） |
| **现行** EULA（归档页 “Last updated: January 26, 2026”），授权与限制条款与上版逐字相同 | Attachment A 新增 “CUDA Headers for Runtime Compilation”，其中**包含 `cuda.h`**、`cuda_runtime_api.h` 等：“may be distributed with applications developed by you”，并受 1.1.2 的分发要求约束（应用须有实质性额外功能、分发条款须与本协议一致、不得使 SDK 受开源许可证约束等） | **有条件的许可依据**；条款没有说明它是否适用于更早版本取得的副本，也没有说明“私有源码仓库”是否满足“以目标代码形式并入应用”的表述 → **现有证据不足，由仓库所有者决定是否采用** |

处理结果（仓库所有者 2026-12-30 决定）：采用方案 B。本发布仓库不含 TileLang-RISCV 的源码和 Git 历史，因此不含 `cuda.h` 及其历史版本，也不对 NVIDIA 的条款作判定；同事运行 `bootstrap-upstream.py` 时，该文件随上游公开仓库的基线源码直接取得。

### 2.2 NVIDIA 来源但带 Apache-2.0 许可文本：已确认允许共享（保留声明即可）

| 文件 | 大小 / 来源 | 文件内许可 |
|---|---|---|
| `src/tl_templates/cuda/cuda_bf16_fallbacks.cuh` | 8,253 B；文件头注明取自 NVIDIA FasterTransformer v5.2.1 | Apache License 2.0 全文 |
| `src/tl_templates/cuda/cuda_bf16_wrapper.h` | 867 B；同上 | Apache License 2.0 全文 |
| `src/tl_templates/cuda/nvrtc_std.h`（3 个历史版本，现行为 5,405 B） | SPDX-FileCopyrightText: Copyright (c) 2025 NVIDIA CORPORATION & AFFILIATES | `SPDX-License-Identifier: Apache-2.0` |

这三个文件属于 CUDA 模板，不参与 RISC-V 编译流程；分发时保留版权与许可声明。

### 2.3 其它带 “All rights reserved” 的文件

其余命中项（`examples/bitnet-1.58b/` 的 HuggingFace 代码、源自 TVM 的 `tilelang/carver/common_schedules.py` 与 `tilelang/quantize/quantization.py`、上游自己的 `testing/python/transform/test_tilelang_transform_split_host_device.py`）文件头均带 Apache-2.0 声明或属上游项目自身代码（受根 MIT 许可），未见同类限制。`src/target/stubs/` 下的 `cuda.cc`、`cudart.cc`、`nvrtc.cc`、`hip*.cc`、`hip.h`、`vendor/hip_runtime.h` 是上游自己编写的桩声明，文件头没有 NVIDIA/AMD 的版权声明。

## 3. 其它检查范围与结论

- 本仓库不带上游 Git 历史和上游贡献者信息。三个补丁的提交说明和作者信息（仓库所有者的 GitHub noreply 地址）原样保留。
- 集成目录与新增集成文件：未发现凭据、私钥、本机绝对路径或内部端点（模式扫描，见 VALIDATION）；原始 Git 对象库不含工作机路径模式。
- 不发布 Buddy/LLVM/gem5 源码或二进制、Timing 补丁/模拟器配置、Ztt Spec 原件、MutaKernel 参考代码、完整 gem5 结果或 Trace。gem5 只记录来源、差异和历史结果范围。

## 4. 本页引用的公开资料（只读访问，2026-12-30）

- NVIDIA CUDA Toolkit EULA（现行）：https://docs.nvidia.com/cuda/eula/index.html ，页面标注 Last updated: January 26, 2026。
- NVIDIA CUDA Toolkit 12.4 EULA（归档）：https://docs.nvidia.com/cuda/archive/12.4.0/eula/index.html ，页面标注 Last updated: January 12, 2024。
- 上游基线提交的 LICENSE：https://raw.githubusercontent.com/RuyiAI-Stack/tilelang-riscv/23984e73683976e956a75339c8a0ee0881e18d0f/LICENSE （与本地 LICENSE 的 SHA-256 相同：`f70e5cdc24c3797a…`）。

## 5. 本人原创内容的使用许可

- **本人原创内容**按仓库根目录的 [LICENSE](../../LICENSE) 提供：版权所有者保留所有权利，不采用 MIT、Apache 等开源许可证；**任何人无需申请即可免费下载、编译、运行和测试，并用于技术学习和性能比较**。商业使用、向第三方再分发等其它权利由版权所有者保留。
- **不改变已有内容的许可条件**：补丁所修改的 `src/target/codegen_riscv.cc` 和测试文件属于上游 TileLang-RISCV（MIT），应用补丁后这些文件里上游原有的部分仍受上游 MIT 许可并保留版权声明（原文见 [THIRD-PARTY-NOTICES.md](../../THIRD-PARTY-NOTICES.md)）；Buddy-MLIR、LLVM、TVM 等依赖按各自许可从上游取得，不在本仓库里。
- **公开不等于第三方内容可以任意再分发**：上游基线里的 `cuda.h` 等文件由使用者直接从上游取得，受各自的许可约束。
- **待确认**：本人原创内容和补丁新增代码今后是否采用正式的开源许可证、是否向上游贡献。
