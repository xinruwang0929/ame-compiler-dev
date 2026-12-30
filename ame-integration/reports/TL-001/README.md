# TL-001：普通并行循环结构化识别

- 提交 `752adf4e889505b6ab6fc3e5504a072589d8da41`，父提交 `23984e73683976e956a75339c8a0ee0881e18d0f`。合计 **+518 / −34**（含测试）。
- [src/target/codegen_riscv.cc](https://github.com/RuyiAI-Stack/tilelang-riscv/blob/07397f10d96685fac3f2f7b1ae95e8472b155ce1/src/target/codegen_riscv.cc)（+202/−32）：新增 `MatchBareParallelElementwiseNest`、`CheckElementwiseNestAccesses`、`BuffersMayAlias`、`HasLowerableBufferLayout`，扩展 `MatchElementwiseLoopNest` 和结构化表达式检查。对无 `BlockRealize` 的 `T.Parallel` 完美嵌套，在布局、纯表达式、写入覆盖与别名条件可证明时，复用原发射器生成带 parallel 轴的 `linalg.generic`。不使用算子名或输入形状特判。
- 测试：新增 [test_bare_parallel_ops.py](https://github.com/RuyiAI-Stack/tilelang-riscv/blob/07397f10d96685fac3f2f7b1ae95e8472b155ce1/testing/python/riscv/codegen_ops/test_bare_parallel_ops.py)，更新 [test_cooperative_thread_rejections.py](https://github.com/RuyiAI-Stack/tilelang-riscv/blob/07397f10d96685fac3f2f7b1ae95e8472b155ce1/testing/python/riscv/codegen_ops/test_cooperative_thread_rejections.py) 中两处断言，以同时接受结构化后的 generic 和保留的标量并行循环。
- 原归档的最小 i32 例显示 `linalg.generic` 0→1、AME 操作 0→11；两个官方 MHC 算子在该单项修改下保持等价，仍受偏移等规则限制。静态指令变化不是性能收益，没有为本项运行 gem5。TL-002 扩展这套匹配。

查看：`git diff baseline-original..tl001 -- src/ testing/`。
