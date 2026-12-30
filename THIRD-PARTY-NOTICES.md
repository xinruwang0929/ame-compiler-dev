# 第三方许可与归属

本仓库只包含本人原创的补丁、脚本、文档和数据，不包含下列任何项目的源码或二进制。这里记录它们的许可和归属；恢复源码或取得依赖时，它们各自的自带许可和版权声明保持不变。

## 1. TileLang-RISCV（MIT 许可）

- 上游：https://github.com/RuyiAI-Stack/tilelang-riscv ，本仓库使用的基线提交 `23984e73683976e956a75339c8a0ee0881e18d0f`。
- 本仓库的三个补丁（`ame-integration/patches/`）修改的是该项目的文件：`src/target/codegen_riscv.cc`，以及 `testing/python/riscv/codegen_ops/` 下的测试文件。补丁里上游原有的代码受上游的 MIT 许可；应用补丁后，恢复出的源码树保留上游的 `LICENSE` 和 `THIRDPARTYNOTICES.txt`。
- 上游基线提交的 `LICENSE` 原文如下（与公开仓库逐字节核对相同）：

```text
    MIT License

    Copyright (c) Tile-AI.
    **During the period from December 1, 2024, to Mar 14, 2025, this project is
    subject to additional collaboration terms with Microsoft Corporation.**

    Permission is hereby granted, free of charge, to any person obtaining a copy
    of this software and associated documentation files (the "Software"), to deal
    in the Software without restriction, including without limitation the rights
    to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
    copies of the Software, and to permit persons to whom the Software is
    furnished to do so, subject to the following conditions:

    The above copyright notice and this permission notice shall be included in all
    copies or substantial portions of the Software.

    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
    OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
    SOFTWARE
```

## 2. 其它依赖（不包含在本仓库中）

| 项目 | 用途 | 许可 |
|---|---|---|
| [TileLang/tvm](https://github.com/TileLang/tvm) | TileLang-RISCV 的子模块，固定提交 `882a7748…` | Apache-2.0 及其自带的第三方声明 |
| [deepseek-ai/TileKernels](https://github.com/deepseek-ai/TileKernels) | 官方算子源码和 benchmark 定义，固定提交 `36d9e45d…` | MIT |
| [buddy-compiler/buddy-mlir](https://github.com/buddy-compiler/buddy-mlir) | 后端，`a10fd4d4…` 和 `5081aad1…` | Apache-2.0 |
| [LLVM](https://github.com/llvm/llvm-project)（经 Buddy 的发布包取得） | 编译器基础设施 | Apache-2.0 with LLVM Exceptions |
| [OpenXiangShan/AME_gem5](https://github.com/OpenXiangShan/AME_gem5) | 归档实验所用的模拟器及其工具链 | 见其仓库的 `LICENSE`（BSD 条款） |

## 3. NVIDIA cuda.h

上游 TileLang-RISCV 的基线源码里有 NVIDIA 的 CUDA 驱动头文件 `src/target/stubs/vendor/cuda.h`，从源码构建前端时需要它。本仓库不分发这个文件；使用者运行恢复脚本时，它直接来自上游公开仓库。它的许可情况和 NVIDIA CUDA Toolkit EULA 的相关条款记录在 [ame-integration/docs/THIRD-PARTY.md](ame-integration/docs/THIRD-PARTY.md)。公开仓库不代表该文件或其它第三方内容可以任意再分发。

## 4. 本人原创内容

本仓库中本人原创内容的使用许可见 [LICENSE](LICENSE)。
