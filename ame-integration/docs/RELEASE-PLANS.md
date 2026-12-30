# 两种 GitHub 发布方式：完整历史（A）与上游基线加补丁（B）

两种方式都保留本研究的三次前端修改，并能得到逐字节相同的 TL-003 源码树。区别在于 GitHub 仓库里**是否包含上游 TileLang-RISCV 的源码和 Git 历史**，因此也决定了仓库是否随带 [THIRD-PARTY.md](THIRD-PARTY.md) 第 2 节的 NVIDIA `cuda.h`。**仓库所有者已决定采用方案 B（2026-12-30）：本仓库就是方案 B 的发布仓库。** 两个独立副本 `~/ame-compiler-dev`（原研究工程）和 `~/ame-compiler-dev-share`（方案 A 的验证副本）保持不变，不用于上传。

## 1. 逐项比较

| 比较项 | 方案 A：完整源码及 Git 历史 | 方案 B：上游基线 + 独立补丁 |
|---|---|---|
| 仓库内容 | 上游 TileLang-RISCV 全部源码及 1,393 个可达提交、TL-001/002/003、`ame-integration/` | 只有本研究自己的内容：`README.md`、`ame-integration/`（含 `patches/` 和 `bootstrap-upstream.py`）。上游源码不在仓库里 |
| 准确恢复 TL-003 源码 | 仓库本身就是原始提交 | **已验证**：从上游基线 `23984e73…` 依次应用三个补丁后，工作树的 tree 哈希等于归档 TL-003 的 `edb23546b169fe6d6e5847b4a01da63878d7f6f7`（逐字节的内容证明） |
| 保留原始修改内容 | 三个原始提交，原 SHA 不变 | 三个 `git format-patch` 文件（作者、日期、完整说明与原始提交相同）；应用后得到的三个提交与原始提交**哈希完全相同**（已验证） |
| 比较每次优化 | `git diff tl001..tl002` 等，直接可用 | bootstrap 之后本地有同样的标签，命令相同 |
| 同事独立开发 | 直接从 `baseline/original` 建分支 | 先运行 bootstrap，再从本地 `baseline/original` 建分支 |
| GitHub 网页比较源码 | 支持 Compare、PR 的源码 diff | **不支持**：网页上看不到 TileLang 源码，只能浏览三个 `.patch` 文本；比较各自的方案要在本地做，或另建包含源码的分支仓库 |
| 第三方历史文件 | 仓库包含 NVIDIA `cuda.h` 及其 4 个历史版本，需要所有者接受 [THIRD-PARTY.md](THIRD-PARTY.md) 2.1 的现行 EULA 依据并保留声明 | **不涉及**：该文件不经过本仓库，同事直接从上游公开仓库取得 |
| 同事额外下载 | 本仓库 + 初始化 TVM、TileKernels 两个子模块 | 本仓库（很小）+ 克隆上游（约 19 MB 的历史，量级与本机镜像相同）+ 同样的两个子模块 |
| 已验证到什么程度 | 本机独立克隆、构建、编译两个算子均已完成（[VALIDATION.md](VALIDATION.md)） | 已验证：默认提交模式下三个提交的哈希与原始提交相同；在公开上游的基线提交上也复现了同一结果。未实际执行：经 GitHub 地址的完整克隆和 `--submodules` 的联网检出 |
| 适合的情形 | 希望同事打开 GitHub 就能看代码、用 PR 比较方案 | 不希望对上游历史里的第三方材料作任何再分发判断 |

## 2. 方案 B 的落地

```text
ame-compiler-dev/                 # GitHub 仓库：全新的历史，只含本研究自己的内容
├── README.md                     # 与方案 A 相同的中文指南，加上 bootstrap 一节
├── .gitignore
└── ame-integration/              # 与方案 A 相同
    ├── patches/TL-001.patch, TL-002.patch, TL-003.patch
    ├── scripts/bootstrap-upstream.py
    └── …（其余脚本、文档、示例、结果）
```

同事的操作：

```bash
git clone <本仓库> && cd ame-compiler-dev
# 取得上游基线并应用三个补丁；生成 baseline/original 分支和 baseline-original、tl001、tl002、tl003 标签
python3 -B ame-integration/scripts/bootstrap-upstream.py --dest ../tilelang-riscv-tl003
export AME_TILELANG_SRC="$PWD/../tilelang-riscv-tl003"
( cd "$AME_TILELANG_SRC" && git submodule update --init -- 3rdparty/tvm 3rdparty/TileKernels \
  && git -C 3rdparty/tvm submodule update --init --recursive )
# 之后与方案 A 相同：source env、build.py frontend、compile.py …
```

`bootstrap-upstream.py` 的做法与核对：克隆上游 → 检出到 `23984e73683976e956a75339c8a0ee0881e18d0f` 并核对 tree 哈希 `9f2d0b00…` → 逐个核对补丁的 SHA-256 并依次应用 → 核对每一步的 tree 哈希（`bdbfb234…`、`209372a0…`、`edb23546…`）→ 建立分支和标签。`--no-commit` 只用 `git apply` 改工作树并用临时索引算 tree 哈希，不产生任何提交，用于只想核对内容的场合。`--upstream` 可以指向镜像或本地克隆。目标目录必须是新目录。

验证方法（已做与未做）：

- **已做**（2026-12-30，发布目录 `~/ame-compiler-dev-publish`）：① 默认提交模式，以本机的上游 bare 镜像为上游：三个提交的哈希依次是 `752adf4e…`、`237be02e…`、`07397f10…`，与原始提交相同，分支和标签已建立；1,288 个源码文件与实验所用版本逐文件相同，子模块指针相同。② 从公开上游仓库按提交哈希取得基线 `23984e73…`（只取提交和 tree 对象及被修改的文件），应用三个补丁后同样得到 `07397f10d96685fac3f2f7b1ae95e8472b155ce1`。③ 把 TVM、TileKernels 的目录副本放进恢复出的源码树，`build.py doctor` 的依赖检查通过。
- **未做**：脚本经 GitHub 地址的完整克隆（同事的默认路径；其中克隆、检出、`git am` 三步与①相同，只是上游地址不同）；`--submodules` 的联网检出；`--own-identity` 和改动后的 `--no-commit` 两种模式（第三阶段验证过旧版脚本的 `--no-commit`）。
- **过程中发现并修正的问题**：`git am` 默认会去掉标题开头的 `[TL-001] `，得到的提交哈希与原始提交不同；现在用 `--keep-non-patch` 保留它。两次未通过的尝试保留在验证目录的 `attempt-1`、`attempt-2`。

## 3. 与方案 A 的关系

`patches/` 和 `bootstrap-upstream.py` 是本仓库取得源码的唯一途径。方案 A（完整历史）没有采用：它的验证副本 `~/ame-compiler-dev-share` 及其构建、编译结果保留在本机作为第二层验证的记录，不上传。
