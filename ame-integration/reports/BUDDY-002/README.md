# BUDDY-002：pre_split_mixes N512 数值与 gem5 ROI

这是 2026-12-29 归档的 N512 个案。两边都是冻结前端 `07397f10…`、同一输入与 p0，比旧 Buddy `a10fd4d4…` 和上游浮点 Buddy `5081aad1…`。旧版 A1/2 复用历史；新 B1/2 分别在 Atomic/Timing 中实测。模拟器版本和 Timing 的本地差异见 [身份核对](../../docs/LLVM-and-gem5.md)。

| 模式 | 旧 ROI cycles | 新 ROI cycles | 增量 |
|---|---:|---:|---:|
| Atomic | 2,206,378 | 2,598,740 | +17.78% |
| Timing | 4,754,628 | 5,613,870 | +18.07% |

输出共 12,288 个元素，与旧路径逐位相同；两种模式均通过原数值验收，FP32 `rtol=2e-6`、`atol=2e-7`，超容限 0 个。`comb` 的 8,192 个元素与 PyTorch FP32 参考逐位相同；完整三输出与参考相比，`post` 有 3 个元素非逐位相同，但在容限内。B1 的已有聚合证实 `mmul.ew` / `madd.ew` 各执行 512 次，16 次均走 AME 路径、fallback 为 0。**浮点 AME 已生效并通过数值验证，不代表性能加速。**

数据：[周期 CSV](../../results/buddy-002-cycles.csv)、[数值汇总](../../results/buddy-002-numerical.md)。适用范围仅 `pre_split_mixes` N512 及归档 gem5/ROI 配置。这里不打包仿真器、MutaKernel 实现、原始日志或 Trace。
