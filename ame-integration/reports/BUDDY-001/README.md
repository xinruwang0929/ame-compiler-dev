# BUDDY-001：浮点 AME 静态接入验证

这是 2026-12-28 归档验证的发布摘要，不是本地后端优化。冻结前端 `07397f10…` 的 TileLang 导出保持不变。旧 Buddy `a10fd4d4…`；新版是上游 [PR #1149](https://github.com/buddy-compiler/buddy-mlir/pull/1149) 的合并提交 `5081aad1e32ed9f5ebf96f30565b73f3c4c4eecb`，没有自主源码修改。两版都使用实际 LLVM `163d6a75…`，不是新版 Buddy gitlink 的 `b6987179…`。完整参数见 [编译说明](../../README.md) 和 [版本清单](../../versions.yaml)。

- p0 中 `pre_split_mixes.bench32` 的 **S6** 被映射为 13 个 AME 操作、13 条静态 Ztt 指令（FP32 `mmul.ew`、`madd.ew` 各 1 条）。S4/S5 含当前规则不覆盖的浮点运算。查看 [映射前 Linalg](../../examples/pre_split_mixes.bench32/linalg.mlir)、[AME 层](../../examples/pre_split_mixes.bench32/kernel.ame.mlir) 和 [汇编](../../examples/pre_split_mixes.bench32/04_kernel.s)。
- `pre_big_fuse.bench4096` 的 p0 仍无 AME，见 [Linalg](../../examples/pre_big_fuse.bench4096/linalg.mlir) / [AME 阶段文本](../../examples/pre_big_fuse.bench4096/kernel.ame.mlir)；其它特化的对照同样未观察到 AME 核心计算。诊断 p1 可转换清零，不是核心计算映射。
- 归档还对照了官方浮点示例、上游 AME 测试、汇编、gem5 译码与规范。这里精简发布示例，不发布这些测试的原始日志、编译中间件或规范原文。本阶段是静态验证，实际数值与周期见 [BUDDY-002](../BUDDY-002/README.md)。
