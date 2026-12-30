# TL-003：共享访问分析与线程分区折叠

- 提交 `07397f10d96685fac3f2f7b1ae95e8472b155ce1`，父提交 `237be02e5216faba7ad1e067676846976509a734`。合计 **+3047 / −104**（含测试）。这是当前冻结前端。
- [src/target/codegen_riscv.cc](https://github.com/RuyiAI-Stack/tilelang-riscv/blob/07397f10d96685fac3f2f7b1ae95e8472b155ce1/src/target/codegen_riscv.cc)（+2270/−104）：`BufferStorageMap` / `BufferAccessVisitor` 统一处理共享访问，`CollectSharedBufferStores`、`StmtReadsAnySharedBuffer` 识别 copy/fill/reduce 的真实读写。`AlignIfElsePhaseOffsets` 与 `SplitAtSharedStorageSync` 对齐阶段依赖。`ReplayEquivalenceAnalyzer`、`BuildThreadPartitionPlan`、`TryEmitFoldedThreadPartition` 识别可验证的线程区间并各发射一次，证明失败保留旧循环。`WriteAfterLoop` 只登记可证明连续的确定写入；`ValueRange` 保守处理整数回绕、下标与类型转换。
- 新增 [test_thread_partition_ops.py](https://github.com/RuyiAI-Stack/tilelang-riscv/blob/07397f10d96685fac3f2f7b1ae95e8472b155ce1/testing/python/riscv/codegen_ops/test_thread_partition_ops.py)（777 行；已有验证统计 47 个测试）。TL-003 在 TL-002 上独立提交，两次审阅修订是 TL-003 的组成部分，不拆成额外发布提交。
- 原归档：`pre_big_fuse` 适用对象的两个 96 次串行线程循环去除，`pre_split_mixes` 到目标文件为止与 TL-002 相同。宿主数值对照通过。每 token 的静态控制流估算不能换算为实际加速；没有为本项运行 gem5。正式源码内容与归档前的两文件构建一致。

查看：`git diff tl002..tl003 -- src/ testing/`。
