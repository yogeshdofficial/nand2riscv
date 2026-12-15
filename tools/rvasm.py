"""Tiny RV32IM assembler: labels, ABI names, common pseudo-ops.  assemble(text) -> list[int] words."""
import re

ABI = "zero ra sp gp tp t0 t1 t2 s0 s1 a0 a1 a2 a3 a4 a5 a6 a7 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 t3 t4 t5 t6".split()
REG = {f"x{i}": i for i in range(32)} | {n: i for i, n in enumerate(ABI)} | {"fp": 8}

R = {  # name: (funct7, funct3)
    "add": (0, 0), "sub": (0x20, 0), "sll": (0, 1), "slt": (0, 2), "sltu": (0, 3), "xor": (0, 4),
    "srl": (0, 5), "sra": (0x20, 5), "or": (0, 6), "and": (0, 7),
    "mul": (1, 0), "mulh": (1, 1), "mulhsu": (1, 2), "mulhu": (1, 3),
    "div": (1, 4), "divu": (1, 5), "rem": (1, 6), "remu": (1, 7)}
I = {"addi": 0, "slti": 2, "sltiu": 3, "xori": 4, "ori": 6, "andi": 7}
SH = {"slli": (0, 1), "srli": (0, 5), "srai": (0x20, 5)}
LD = {"lb": 0, "lh": 1, "lw": 2, "lbu": 4, "lhu": 5}
ST = {"sb": 0, "sh": 1, "sw": 2}
BR = {"beq": 0, "bne": 1, "blt": 4, "bge": 5, "bltu": 6, "bgeu": 7}


def _num(s):
    return int(s.replace("_", ""), 0)


def _reg(s):
    try:
        return REG[s.strip()]
    except KeyError:
        raise ValueError(f"bad register '{s}'")


def _mem(s):                                   # "imm(rs)"
    m = re.fullmatch(r"\s*(-?\w*)\s*\(\s*(\w+)\s*\)\s*", s)
    if not m:
        raise ValueError(f"bad memory operand '{s}'")
    return (_num(m.group(1)) if m.group(1) else 0), _reg(m.group(2))


def _fits(v, bits):
    return -(1 << (bits - 1)) <= v < (1 << (bits - 1))


def enc_r(f7, rs2, rs1, f3, rd, op): return f7 << 25 | rs2 << 20 | rs1 << 15 | f3 << 12 | rd << 7 | op
def enc_i(imm, rs1, f3, rd, op): return (imm & 0xFFF) << 20 | rs1 << 15 | f3 << 12 | rd << 7 | op
def enc_s(imm, rs2, rs1, f3, op):
    imm &= 0xFFF
    return (imm >> 5) << 25 | rs2 << 20 | rs1 << 15 | f3 << 12 | (imm & 31) << 7 | op
def enc_b(imm, rs2, rs1, f3, op):
    imm &= 0x1FFF
    return ((imm >> 12) << 31 | ((imm >> 5) & 63) << 25 | rs2 << 20 | rs1 << 15 | f3 << 12 |
            ((imm >> 1) & 15) << 8 | ((imm >> 11) & 1) << 7 | op)
def enc_u(imm, rd, op): return (imm & 0xFFFFF) << 12 | rd << 7 | op
def enc_j(imm, rd, op):
    imm &= 0x1FFFFF
    return ((imm >> 20) << 31 | ((imm >> 1) & 0x3FF) << 21 | ((imm >> 11) & 1) << 20 |
            ((imm >> 12) & 0xFF) << 12 | rd << 7 | op)


def _expand(line):
    """pseudo-instruction -> list of real (mnemonic, args) pairs; sizes must not depend on labels."""
    m, *rest = line.split(None, 1)
    a = [x.strip() for x in rest[0].split(",")] if rest else []
    if m == "nop":  return [("addi", ["x0", "x0", "0"])]
    if m == "mv":   return [("addi", [a[0], a[1], "0"])]
    if m == "not":  return [("xori", [a[0], a[1], "-1"])]
    if m == "neg":  return [("sub", [a[0], "x0", a[1]])]
    if m == "seqz": return [("sltiu", [a[0], a[1], "1"])]
    if m == "snez": return [("sltu", [a[0], "x0", a[1]])]
    if m == "j":    return [("jal", ["x0", a[0]])]
    if m == "jr":   return [("jalr", ["x0", f"0({a[0]})"])]
    if m == "ret":  return [("jalr", ["x0", "0(ra)"])]
    if m == "call": return [("jal", ["ra", a[0]])]
    if m == "beqz": return [("beq", [a[0], "x0", a[1]])]
    if m == "bnez": return [("bne", [a[0], "x0", a[1]])]
    if m == "bltz": return [("blt", [a[0], "x0", a[1]])]
    if m == "bgez": return [("bge", [a[0], "x0", a[1]])]
    if m == "bgt":  return [("blt", [a[1], a[0], a[2]])]
    if m == "ble":  return [("bge", [a[1], a[0], a[2]])]
    if m == "jal" and len(a) == 1: return [("jal", ["ra", a[0]])]
    if m == "jalr" and len(a) == 1: return [("jalr", ["ra", f"0({a[0]})"])]
    if m == "li":
        v = _num(a[1])
        v = (v + (1 << 31)) % (1 << 32) - (1 << 31)
        if _fits(v, 12):
            return [("addi", [a[0], "x0", str(v)])]
        hi, lo = (v + 0x800) >> 12, ((v & 0xFFF) ^ 0x800) - 0x800
        out = [("lui", [a[0], str(hi & 0xFFFFF)])]
        if lo:
            out.append(("addi", [a[0], a[0], str(lo)]))
        return out
    return [(m, a)]


def assemble(text: str, base: int = 0) -> list[int]:
    items, labels, pc = [], {}, base
    for raw in text.splitlines():
        for line in re.split(r"#|//", raw)[0].split(";"):      # ';' separates statements
            line = line.strip()
            while ":" in line:
                lab, line = line.split(":", 1)
                labels[lab.strip()] = pc
                line = line.strip()
            if not line:
                continue
            if line.startswith(".word"):
                for w in line[5:].split(","):
                    items.append((pc, ".word", [w.strip()])); pc += 4
                continue
            for m, a in _expand(line):
                items.append((pc, m, a)); pc += 4

    def val(s, pc, rel=False):
        s = s.strip()
        if s in labels:
            return labels[s] - pc if rel else labels[s]
        return _num(s)

    out = []
    for pc, m, a in items:
        try:
            if m == ".word":      w = _num(a[0]) & 0xFFFFFFFF
            elif m in R:          f7, f3 = R[m]; w = enc_r(f7, _reg(a[2]), _reg(a[1]), f3, _reg(a[0]), 0x33)
            elif m in I:          w = enc_i(val(a[2], pc), _reg(a[1]), I[m], _reg(a[0]), 0x13)
            elif m in SH:         f7, f3 = SH[m]; w = enc_i(f7 << 5 | (val(a[2], pc) & 31), _reg(a[1]), f3, _reg(a[0]), 0x13)
            elif m in LD:         o, r = _mem(a[1]); w = enc_i(o, r, LD[m], _reg(a[0]), 0x03)
            elif m in ST:         o, r = _mem(a[1]); w = enc_s(o, _reg(a[0]), r, ST[m], 0x23)
            elif m in BR:         w = enc_b(val(a[2], pc, True), _reg(a[1]), _reg(a[0]), BR[m], 0x63)
            elif m == "jal":      w = enc_j(val(a[1], pc, True), _reg(a[0]), 0x6F)
            elif m == "jalr":     o, r = _mem(a[1]); w = enc_i(o, r, 0, _reg(a[0]), 0x67)
            elif m == "lui":      w = enc_u(val(a[1], pc), _reg(a[0]), 0x37)
            elif m == "auipc":    w = enc_u(val(a[1], pc), _reg(a[0]), 0x17)
            elif m == "ecall":    w = 0x00000073
            elif m == "ebreak":   w = 0x00100073
            elif m == "fence":    w = 0x0FF0000F
            else:                 raise ValueError(f"unknown instruction '{m}'")
        except (ValueError, IndexError) as e:
            raise ValueError(f"@{pc:#x} {m} {', '.join(a)}: {e}") from None
        out.append(w & 0xFFFFFFFF)
    return out
