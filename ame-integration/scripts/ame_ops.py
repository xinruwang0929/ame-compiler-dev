"""静态 Ztt v0.6 统计；移植自研究工程 scripts/ame_ops.py，保留原分类与计数口径。"""
from __future__ import annotations

import collections
import re


ZTT_INSTRUCTIONS = frozenset("""
agettyp ame.acquire ame.release asettyp mabs.ew mabsdiff.ew mabsdiff.ew.x madd.ew madd.ew.x mand.ew mand.ew.x mandnot.ew
mandnot.ew.x mbcast.m.x mcmovge.ew mcmovlt.ew mcmpge.ew mcmpge.ew.x mcmplt.ew mcmplt.ew.x mcolbcast.ew.x mcolgather.ew
mcolid.ew mcolscatadd.ew mcolscatmax.ew mcolshift.ew.x mcolunzip.ew mcolzip.ew mconv.ew mcos.ew mexp2.ew mfrintm.ew mfrintn.ew
mfrintp.ew mfrintz.ew mgettyp mhdiff.ew mhdiff.ew.x mldexp.ew mldexp.ew.x mldexpacc.ew mldexpacc.ew.x mlog2.ew mlog2sub.ew
mlog2sub.ew.x mls.1r mls.cm mls.rm mls.st mls.tst mmax.ew mmax.ew.x mmean.ew mmean.ew.x mmin.ew mmin.ew.x mmov.a.m mmov.m.a
mmov.m.m mmove16.m.x mmove16.x.m mmove32.m.x mmove32.x.m mmove64.m.x mmove64.x.m mmove8.m.x mmove8.x.m mmul.ew mmul.ew.x
mmulacc.2d mmulacc.ew mmulacc.ew.x mmulaccneg.2d mmulaccneg.ew mmulaccneg.ew.x mmuladd.ew mmuladd.ew.x mmulatacc.2d
mmulataccneg.2d mmulbtacc.2d mmulbtaccneg.2d mmulneg.ew mmulneg.ew.x mmulsub.ew mmulsub.ew.x mor.ew mor.ew.x mornot.ew
mornot.ew.x mpack.ew.x mprefixadd.col mprefixadd.row mprefixmax.col mprefixmax.row mrdexp.ew mrdexpacc.ew mrec.ew
mreduceadd.col mreduceadd.row mreducemax.col mreducemax.row mreducemin.col mreducemin.row mrowbcast.ew.x mrowgather.ew
mrowid.ew mrowscatadd.ew mrowscatmax.ew mrowshift.ew.x mrowunzip.ew mrowzip.ew mrsqrt.ew mselge.ew msellt.ew msettyp msin.ew
msll.ew msll.ew.x msqrt.ew msra.ew msra.ew.x msrl.ew msrl.ew.x mss.1r mss.cm mss.rm mss.st mss.tst msub.ew msub.ew.x
msublog2.ew msublog2.ew.x mtanh.ew munpack.ew.x mxor.ew mxor.ew.x mzero.2d.acc mzero.2d.m
""".split())

# 类别及其顺序（报告里按这个顺序列出）。
CATEGORIES = ("ownership", "config", "load", "store", "matrix", "elementwise", "broadcast", "reduction", "conversion", "math", "move", "zero")
CATEGORY_NAMES = {"ownership": "acquire / release", "config": "配置（msettyp、asettyp、mgettyp、agettyp）", "load": "加载（mls.*）",
                  "store": "存储（mss.*）", "matrix": "矩阵乘累加（*.2d、mmulacc.ew*）", "elementwise": "逐元素计算",
                  "broadcast": "广播（mbcast、m*bcast、m*shift）", "reduction": "归约（mreduce*、mprefix*）",
                  "conversion": "类型转换（mconv.ew）", "math": "数学函数（mexp2、mlog2、mrec、mrsqrt、msqrt、mtanh、msin、mcos、mfrint*）",
                  "move": "搬移（mmov.*、mmove*、mpack / munpack）", "zero": "清零（mzero.2d.*）", "other": "其他"}
# 计算类：真正做数值运算的操作。只增加配置、加载存储而不增加计算，不算映射成功。
COMPUTE_CATEGORIES = ("matrix", "elementwise", "reduction", "conversion", "math")
# 近似指令：硬件用逼近实现，与标量 libm / 除法的结果有 ULP 级差异，需要数值验证。
APPROXIMATE_MATH = frozenset(("mexp2.ew", "mlog2.ew", "mlog2sub.ew", "mlog2sub.ew.x", "msublog2.ew", "msublog2.ew.x", "mrec.ew",
                              "mrsqrt.ew", "msqrt.ew", "mtanh.ew", "msin.ew", "mcos.ew", "mmean.ew", "mmean.ew.x"))
PACK_UNPACK = re.compile(r"^(mmov\.|mmove\d+\.|mpack\.|munpack\.)")

# MLIR 文本里的 AME 操作名：`ame.madd.ew`。前面的字符不能是标识符字符，也不能是类型（!ame.…）、符号引用（@）、属性（#）或字符串（"）。
# 注释里的 ame.* 不算（2026-12-18：023 的 MLIR 头部注释提到 3 条 ame.* 指令，旧写法把它们数成了操作，157 应为 154）。
AME_OP = re.compile(r'(?<![A-Za-z0-9_.!@#"])ame\.([a-z][a-z0-9_]*(?:\.[a-z0-9_]+)*)')
COMMENT = re.compile(r"//[^\n]*")
# LLVM IR / LLVM dialect 里调用的 Ztt intrinsic：`llvm.riscv.ztt.madd.ew.triscv.ztt.matrix_f32_4_4t...`。
INTRINSIC = re.compile(r"llvm\.riscv\.ztt\.([a-z][a-z0-9_]*(?:\.[a-z0-9_]+)*)")
# 反汇编的一行：` 1e:\ta49006ab\tame.acquire\ta3, zero`。重定位行（R_RISCV_…）的第二个字段不是十六进制编码，不会匹配。
INSTRUCTION = re.compile(r"^\s*([0-9a-f]+):\s+([0-9a-f]{2}(?: [0-9a-f]{2})*|[0-9a-f]+)\s+(\S+)[ \t]?(.*)$")
FUNCTION = re.compile(r"^([0-9a-f]+) <([^>]+)>:$")

# 标量指令的类别。判定顺序：Ztt → CSR → 向量 → 加载存储 → 浮点 → 分支跳转 → 整数 → 其他。
CSR = re.compile(r"^csr[rwsci]{1,3}i?$")
VECTOR = re.compile(r"^v[a-z0-9.]")
# 加载、存储、原子操作（含压缩形式，如 c.lw、c.sdsp）。sub、slli 这类以 s 开头的整数指令不在此列。
LOAD_STORE = re.compile(r"^(?:c\.|zcf\.|zcd\.)?(?:l[bhwud]+|lwu|fl[wd]|s[bhwd]|fs[wd]|lr\.[wd]|sc\.[wd]|amo[a-z]+\.[wd])(?:sp)?$")
FLOAT = re.compile(r"^f[a-z]")
BRANCH_JUMP = re.compile(r"^(?:c\.)*(?:beq|bne|blt|bge|bltu|bgeu|blez|bgez|bltz|bgtz|bgt|ble|beqz|bnez|j|jal|jalr|jr|ret|call|tail|"
                         r"ecall|ebreak|mret|wfi|fence[a-z.]*)$")
INTEGER = re.compile(r"^(?:c\.)*(?:add|sub|mul|div|rem|and|or|xor|sll|srl|sra|slt|sltu|seqz|snez|sltz|sgtz|li|lui|auipc|aui|mv|nop|"
                     r"sext|zext|neg|not|rol|ror|clz|ctz|pcnt|rev|bset|bclr|binv|bext|min|max|cmov|abs)[a-z0-9.]*$")
CLASS_ORDER = ("ztt", "config", "ownership", "csr", "vector", "float", "load_store", "branch_jump", "integer", "other")
CLASS_NAMES = {"ztt": "Ztt（AME）数据与计算指令（加载、存储、计算、广播等）", "config": "Ztt 配置指令（msettyp、asettyp）",
               "ownership": "Ztt acquire / release（ame.acquire、ame.release）",
               "csr": "标量 CSR 读写（含 csrw ametype）", "vector": "向量指令", "load_store": "标量加载 / 存储 / 原子",
               "float": "标量浮点", "branch_jump": "分支与跳转", "integer": "标量整数与立即数", "other": "其他"}


def ame_category(op: str) -> str:
    """AME 操作（`ame.madd.ew` 或 `madd.ew`）的类别；不属于任何已知类别时返回 other。"""
    name = op[4:] if op.startswith("ame.") else op
    base = name.removesuffix(".x")
    if name in ("acquire", "release"):
        return "ownership"
    if name in ("msettyp", "asettyp", "mgettyp", "agettyp"):
        return "config"
    if name.startswith("mls."):
        return "load"
    if name.startswith("mss."):
        return "store"
    if name.endswith(".2d") or base.startswith(("mmulacc", "mmulatacc", "mmulbtacc", "mmulaccneg", "mmulataccneg", "mmulbtaccneg")):
        return "matrix"
    if name.startswith(("mreduce", "mprefix")):
        return "reduction"
    if name == "mconv.ew":
        return "conversion"
    if name in APPROXIMATE_MATH:
        return "math"
    if name.startswith(("mbcast.", "mrowbcast", "mcolbcast", "mrowshift", "mcolshift")):
        return "broadcast"
    if PACK_UNPACK.match(name):
        return "move"
    if name.startswith("mzero."):
        return "zero"
    return "elementwise" if name.startswith("m") and "." in name else "other"


def without_comments(text: str) -> str:
    """去掉 `//` 注释。MLIR 和 LLVM IR 的注释都是这个写法。"""
    return COMMENT.sub("", text)


def count_ame_ops(text: str) -> collections.Counter:
    """一段 MLIR 文本里的 AME 操作：{名字（不带 ame.）: 个数}。注释、类型、符号引用里的 ame.* 不算。

    这是“00 阶段的 AME 操作数”的唯一实现：compile.py 的 build.json 统计、static_analysis.py、op_coverage.py 都调用它。
    """
    return collections.Counter(match.group(1) for match in AME_OP.finditer(without_comments(text)))


def ztt_intrinsics(text: str) -> dict:
    """LLVM IR（03）或 LLVM dialect 的 MLIR（01、02）里 Ztt intrinsic 的调用点：{"calls": 个数, "kinds": {指令名: 个数}}。

    只数调用，不数函数声明（LLVM IR 的 declare 行、MLIR 的 llvm.func 声明）。调用点的名字去掉类型后缀之后就是 Ztt 指令名
    （llvm.riscv.ztt.madd.ew.triscv.ztt.matrix_f32_4_4t.i64 → madd.ew），所以 kinds 可以和 00 阶段的 AME 操作、反汇编里的 Ztt 指令对照。
    2026-12-18 之前的写法数的是文本里出现的次数，把声明也数了进去（014 是 673 个调用点，旧数是 684；023 是 154，旧数是 173）。
    """
    calls, declared = collections.Counter(), collections.Counter()
    for line in text.splitlines():
        found = INTRINSIC.findall(without_comments(line))
        if not found:
            continue
        names = [re.sub(r"\.triscv\..*$", "", name) for name in found]
        names = [re.sub(r"\.(?:i\d+|ptr|f\d+)$", "", name) for name in names]
        target = declared if re.match(r"\s*(declare\b|llvm\.func\b)", line) else calls
        target.update(names)
    return {"calls": sum(calls.values()), "kinds": dict(calls.most_common()), "declarations": sum(declared.values())}


def is_ztt(mnemonic: str) -> bool:
    return mnemonic in ZTT_INSTRUCTIONS


def instructions(disassembly: str) -> list:
    """反汇编文本里的指令：[(地址, 助记符, 操作数)]。"""
    rows = []
    for line in disassembly.splitlines():
        match = INSTRUCTION.match(line)
        if match:
            rows.append((int(match[1], 16), match[3], match[4].strip()))
    return rows


def functions(disassembly: str) -> dict:
    """反汇编文本按函数分开：{函数名: [(地址, 助记符, 操作数), …]}，保持出现顺序。函数头之前的指令归入 ""。"""
    out: dict = {}
    current = ""
    for line in disassembly.splitlines():
        head = FUNCTION.match(line)
        if head:
            current = head[2]
        match = INSTRUCTION.match(line)
        if match:
            out.setdefault(current, []).append((int(match[1], 16), match[3], match[4].strip()))
    return out


def scalar_class(mnemonic: str) -> str:
    """一条指令的类别（助记符，不带操作数）。Ztt 指令再细分出配置和 acquire / release。"""
    m = mnemonic.split()[0]
    if m in ZTT_INSTRUCTIONS:
        return ame_category(m) if ame_category(m) in ("config", "ownership") else "ztt"
    if CSR.match(m):
        return "csr"
    if VECTOR.match(m):
        return "vector"
    if LOAD_STORE.match(m):
        return "load_store"
    if FLOAT.match(m):
        return "float"
    if BRANCH_JUMP.match(m):
        return "branch_jump"
    if INTEGER.match(m):
        return "integer"
    return "other"


def classify(rows) -> collections.Counter:
    """一组指令 [(地址, 助记符, 操作数)] 按类别的计数。"""
    return collections.Counter(scalar_class(mnemonic) for _, mnemonic, _ in rows)


def ztt_histogram(rows) -> collections.Counter:
    """一组指令里 Ztt 指令按助记符的计数。"""
    return collections.Counter(mnemonic.split()[0] for _, mnemonic, _ in rows if mnemonic.split()[0] in ZTT_INSTRUCTIONS)


ZTT_CATEGORIES = CATEGORIES


def ztt_statistics(disassembly) -> dict:
    """一段反汇编（文本，或 instructions() 的结果）的 Ztt 指令统计——全工程唯一的实现。

    返回：instructions（指令总数）、total（Ztt 指令总数）、config、ownership、load、store、matrix、elementwise、broadcast、
    reduction、conversion、math、move、zero、other（Ztt 指令按类别；config 和 ownership 之外的都是数据与计算指令）、
    data_compute（= total − config − ownership）、csr（标量 CSR 读写指令数，例如 csrw amestype；不是 Ztt 指令，单列）、
    histogram（Ztt 指令按助记符）、functions（这段反汇编里的函数名，按出现顺序）。
    统计范围由调用方决定：传入 kernel.dis 就是 kernel 函数本身；传入 05_kernel.dis 是目标文件的全部函数。
    """
    rows = disassembly if isinstance(disassembly, list) and (not disassembly or isinstance(disassembly[0], tuple)) else instructions(disassembly)
    histogram = ztt_histogram(rows)
    categories = collections.Counter()
    for name, count in histogram.items():
        categories[ame_category(name)] += count
    functions = re.findall(r"^[0-9a-f]+ <([^>]+)>:$", disassembly, re.M) if isinstance(disassembly, str) else []
    csr = sum(1 for _, mnemonic, _ in rows if scalar_class(mnemonic) == "csr")
    return {"instructions": len(rows), "total": sum(histogram.values()),
            **{name: categories.get(name, 0) for name in ZTT_CATEGORIES}, "other": categories.get("other", 0),
            "data_compute": sum(histogram.values()) - categories.get("config", 0) - categories.get("ownership", 0),
            "csr": csr, "histogram": dict(histogram.most_common()), "functions": functions}
