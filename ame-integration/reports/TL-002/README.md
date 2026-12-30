# TL-002：偏移索引及标量广播识别

- 提交 `237be02e5216faba7ad1e067676846976509a734`，父提交 `752adf4e889505b6ab6fc3e5504a072589d8da41`。合计 **+665 / −46**（含测试）。
- [src/target/codegen_riscv.cc](https://github.com/RuyiAI-Stack/tilelang-riscv/blob/07397f10d96685fac3f2f7b1ae95e8472b155ce1/src/target/codegen_riscv.cc)（+436/−46）：扩展 `StructuredExprAnalyzer::ClassifyIndices`、`StructuredRegionExprLowerer`、`ValidateBufferForPattern` 和 `TryLowerElementwiseLoopNest`。常量偏移或非整块的合法读取变成 `memref.subview`，固定下标且无别名的读取只做一次并作为 generic 标量输入。先检查后发射；证明不了则完全回退。
- 新增 [test_offset_and_scalar_ops.py](https://github.com/RuyiAI-Stack/tilelang-riscv/blob/07397f10d96685fac3f2f7b1ae95e8472b155ce1/testing/python/riscv/codegen_ops/test_offset_and_scalar_ops.py) 覆盖整块、偏移、标量、别名和回退。
- 原归档：`pre_split_mixes` 的 S4–S6 产生 3 个 generic、6 个子视图，`pre_big_fuse` 产生 1 个 generic；旧 Buddy 不将这些 FP32 generic 转到 AME。将 generic 还原成循环的检查和宿主数值差分支持语义保持；没有测量 Ztt 或仿真性能。TL-002 依赖 TL-001 的裸并行匹配。

查看：`git diff tl001..tl002 -- src/ testing/`。
