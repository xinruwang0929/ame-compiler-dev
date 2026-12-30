# 发布记录与检查单

**已发布：https://github.com/xinruwang0929/ame-compiler-dev ，Public，默认分支 `main`，首次正式提交 `cc4b6fc382ad144c0d27dd30366e3641499d3702`（2026-12-30）。验证结果见 [VALIDATION.md](VALIDATION.md) 第 10 节。** 本仓库只含本人原创的内容：三个补丁、恢复脚本和集成内容，不含 TileLang-RISCV 的源码和 Git 历史。发布方式为方案 B（上游固定基线 + 补丁），见 [RELEASE-PLANS.md](RELEASE-PLANS.md)。

## 1. 公开发布前的检查（2026-12-30）

| 检查 | 结果 |
|---|---|
| 是否含 `cuda.h` 或上游 Git 历史对象 | 不含。仓库历史只有本人的发布提交，没有上游对象；工作树里没有该文件 |
| 是否含上游或第三方源码、恢复出的 TileLang 源码 | 不含。只有三个补丁（本人修改的 diff）和由官方算子生成的文本示例 |
| 是否含 LLVM、Buddy、gem5、工具链二进制、缓存和构建产物 | 不含；`.ame-work/` 和 `local.env` 被忽略 |
| 嵌套 Git 仓库、意外的 gitlink | 没有 |
| 密码、Token、私钥、凭据、带认证信息的地址 | 没有（模式扫描） |
| 个人真实邮箱、内部地址、个人主目录绝对路径 | 没有。只有 GitHub 用户名和 GitHub 的 noreply 地址 |
| 补丁里的署名 | 作者为仓库所有者的 GitHub noreply 地址，另有 `Co-Authored-By: Claude Code <noreply@anthropic.com>`，按仓库所有者要求原样保留 |
| 恢复脚本使用的上游地址和固定版本 | 全部是公开的 GitHub 地址和公开提交 |
| TL-001/002/003 | 三个补丁的文件和行数与原始提交一致；恢复后三个提交的哈希与原始提交相同 |
| 浮点 Buddy 集成脚本和实验结果 | 都在 |
| 使用许可 | 本人原创内容见根目录 `LICENSE`；第三方见 `THIRD-PARTY-NOTICES.md` |

## 2. 发布步骤

只暂存审核过的文件，不使用不限范围的 `git add .`：

```bash
git config user.name  "xinruwang0929"                                   # 只改本仓库的本地配置
git config user.email "269392951+xinruwang0929@users.noreply.github.com"
git add -- README.md LICENSE THIRD-PARTY-NOTICES.md .gitignore ame-integration
git status; git diff --cached --stat; git diff --cached --check
git commit   # Initial release: TL001-TL003 frontend optimizations and floating-point AME integration
```

创建空的公有仓库（不初始化 README、许可证或 `.gitignore`，不用模板），核对后推送 `main`：

```bash
gh repo create xinruwang0929/ame-compiler-dev --public --description "TileLang RISC-V frontend optimizations (TL001-TL003) and floating-point AME integration with Buddy-MLIR, including compilation workflows and evaluation results."
gh repo view xinruwang0929/ame-compiler-dev --json nameWithOwner,visibility,isEmpty
git remote add origin https://github.com/xinruwang0929/ame-compiler-dev.git
git push -u origin main
```

不要使用 force push，不推送原始研发工程或其它分支，不创建 Release 或版本标签。不授予他人写入权限；公开下载、编译和测试不需要任何权限。

## 3. 公开访问验证

上传后在全新的临时目录里，用不依赖本人登录凭据的匿名 HTTPS 克隆，再用克隆下来的工程执行上游源码恢复，并核对 TL-003 的提交和 tree 哈希。实际结果记录在 [VALIDATION.md](VALIDATION.md)。

## 4. LLVM 工具链来源核对的改动与提交前检查（2026-12-30）

仓库所有者审阅后批准提交和推送，并决定把第 10 节验证记录里的本机代理地址换成通用说明。提交前做了下面的检查，只暂存审核过的文件；推送后的核对结果不在本节（本节随该提交一起发布）。

| 文件 | 改动 |
|---|---|
| `toolchains.lock.json` | 新增。两套 LLVM 和 guest 链接器的官方地址、大小、SHA-256、发布提交、源码指针、构建记录、Ztt 扩展来源和逐项验证状态 |
| `scripts/fetch_llvm.py` | 新增。下载（续传）、校验、安装到新目录、与已有安装逐文件比较 |
| `scripts/check_toolchains.py` | 新增。检查三个工具链变量、各阶段会用的工具和交叉污染 |
| `scripts/build.py`、`scripts/common.py` | `frontend --configure-only`；配置后核对 CMake 日志里的 LLVM；前端构建环境去掉 `LLVM_DIR`、`MLIR_DIR`、`Clang_DIR`；锁定文件与版本清单的交叉核对 |
| `versions.yaml` | 前端 LLVM 的源码指针、官方资产和取得方式；后端和链接器的来源说明 |
| `docs/LLVM-TOOLCHAINS.md` | 新增。安装、核对、差异、LLD 的取得、环境检查 |
| `docs/LLVM-and-gem5.md`、`docs/VALIDATION.md`、两个 `README.md`、`env/local.env.example`、`CHANGELOG.md` | 去掉“前端 LLVM 公开来源未落实”的旧说法，写入已核实的来源和命令；验证记录第 11 节 |

本轮对这些文件做过的检查：

| 检查 | 结果 |
|---|---|
| 范围 | 修改 10 个、新增 4 个，都是脚本、配置和文档；仓库里最大的文件仍是已有的 `TL-003.patch`（145 KB），没有二进制、压缩包、安装目录或构建产物 |
| 个人主目录绝对路径、本机用户名、个人真实邮箱、凭据 | 全仓库扫描没有；命中的只有算子代码和用例里的 `tokens` 变量 |
| 内部地址 | 第 10 节原有的验证记录里有一处本机代理地址（随 `f46d1246…` 发布），本次提交换成不含地址的通用说明。历史提交不重写，旧提交里仍然有它。全仓库没有私有地址和代理端口 |
| 锁定文件 | 与 versions.yaml 的共有字段一致；分片和压缩包的 SHA-256 与上游校验和文件一致；10 项（分支指向、gitlink、标签对应的提交、资产大小和 digest）与 GitHub API 一致 |
| 脚本 | pyflakes 对 4 个脚本无告警。`fetch_llvm.py` 的复用、完整残片、拒绝覆盖、坏包四条路径，`check_toolchains.py` 的 8 种环境，`build.py inspect-llvm`、`doctor` 都按设计工作（[VALIDATION.md](VALIDATION.md) 第 11 节） |
| 文档 | 仓库里 17 个 Markdown 文件的 101 个相对链接全部有效。根 README 的快速开始扩展为完整十步，命令与脚本逐条核对；其中的 AME 检查命令在归档的运行上实测为 13、13、13 |
| 没有做 | 没有在公开克隆出来的工程里按新文档从零执行安装命令；全新环境完整编译复现未验证 |
