# AME 集成记录

- 基线 `23984e73` 与前端 `TL-001`、`TL-002`、`TL-003` 保留为原始四个提交，不重写历史。
- BUDDY-001：固定上游 Buddy-MLIR `5081aad1`（PR #1149），验证浮点 AME 静态路径；不改变旧版 Buddy 性能对照身份。
- BUDDY-002：`pre_split_mixes` N512 已有数值和 Atomic/Timing ROI，正确但慢约 18%；不是加速发布。
- BUDDY-RCA-001：用已有产物和聚合统计分析性能退化；不补采 Trace。
- 独立发布准备（2026-12-29，未提交）：完成依赖/产物审计，将构建和端到端配方移植到集成目录，收录阶段报告、两组测试描述、文本示例及精简结果。
- 第三轮（2026-12-30，未提交）：
  - 精确核对 NVIDIA `cuda.h` 的 5 个历史版本、来源、上游引入与修改提交，以及 CUDA Toolkit 12.4 和现行 EULA 的再分发条款（[docs/THIRD-PARTY.md](docs/THIRD-PARTY.md)）。
  - 新增 `build.py doctor`、`build.py register-buddy`（按哈希登记已有 Buddy 工具）、`compare-runs.py`（逐阶段比较编译输出）、`bootstrap-upstream.py` 与 `patches/`（方案 B：上游基线加补丁）。
  - 依赖检查支持“git 检出”和“与归档指纹相同的目录副本”两种状态；用例输入允许生成用的 NumPy 版本不同，但张量必须逐字节相同；导出进程不再把脚本目录加入模块搜索路径。
  - 在本机完成第二层验证：独立构建前端并重新编译两个算子，结果见 [docs/VALIDATION.md](docs/VALIDATION.md)。没有运行 gem5，没有提交或推送。
- 第四轮（2026-12-30，方案 B 发布目录，未提交）：仓库所有者决定采用方案 B。在 `~/ame-compiler-dev-publish` 建立全新的 Git 仓库，逐字节复制方案 A 副本的 46 个集成文件；`bootstrap-upstream.py` 默认以记录的提交者身份和 `--keep-non-patch` 应用补丁，恢复出的三个提交与原始提交哈希相同，并增加 `--submodules`、`--own-identity`；`build.py` 改为必须用 `AME_TILELANG_SRC` 指向恢复出的源码；文档改为方案 B 的说明，新增根 README 和使用范围声明。在隔离目录里完成了源码恢复验证，见 [docs/VALIDATION.md](docs/VALIDATION.md) 第 9 节。没有重新构建、没有仿真、没有提交或推送。
- 第五轮（2026-12-30，公开发布）：仓库所有者决定改为 Public 公有仓库发布，任何人可下载、编译、运行和测试，用于技术学习和性能比较。新增根目录 `LICENSE`（本人原创内容的使用许可，不是开源许可证）和 `THIRD-PARTY-NOTICES.md`；根 README 按公开使用重写（15 节和英文简介），其它文档里“仅限受邀协作者”的说法相应更新。
- 公开发布（2026-12-30）：首次正式提交 `cc4b6fc3…` 推送到 https://github.com/xinruwang0929/ame-compiler-dev 的 `main`；匿名 HTTPS 克隆、公开上游恢复和 `--submodules` 子模块检出均已验证，随后补充验证记录。
- LLVM-REPRO-001（2026-12-30）：落实两套 LLVM 和 guest 链接器的公开来源。前端 LLVM 是 Buddy-MLIR `release/v0.1.0` 的官方预编译包，后端是 `release/v0.1.11` 的；归档所用的两个安装都与官方包逐文件相同。新增 `toolchains.lock.json`、`scripts/fetch_llvm.py`（下载、续传、校验、安装、与已有安装逐文件比较）、`scripts/check_toolchains.py`（工具链变量与交叉污染检查）和 [docs/LLVM-TOOLCHAINS.md](docs/LLVM-TOOLCHAINS.md)；`build.py frontend` 增加 `--configure-only`，并在配置后核对 CMake 实际找到的 LLVM；`common.py` 增加锁定文件与版本清单的交叉核对。`versions.yaml` 和各文档里“前端 LLVM 公开来源未落实”的旧说法据此更新。验证见 [docs/VALIDATION.md](docs/VALIDATION.md) 第 11 节。没有重建 LLVM，没有重新构建前端或 Buddy，没有运行 gem5。
