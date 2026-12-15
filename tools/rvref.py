"""Golden RV32IM ISA model, written from the spec (independent of the RTL and of the assembler)."""
M32 = 0xFFFFFFFF


def s32(x): return x - (1 << 32) if x & 0x80000000 else x
def sx(v, bits): return v - (1 << bits) if v >> (bits - 1) else v


class Ref:
    def __init__(self, words):
        self.mem = {}                     # byte address -> byte (data + code share one space)
        for i, w in enumerate(words):
            for k in range(4):
                self.mem[4 * i + k] = (w >> 8 * k) & 255
        self.code_end = 4 * len(words)
        self.x = [0] * 32
        self.pc = 0
        self.halted = None                # 'ecall' | 'illegal'
        self.steps = 0

    def ld(self, a, n): return sum(self.mem.get((a + k) & M32, 0) << 8 * k for k in range(n))

    def st(self, a, v, n):
        for k in range(n):
            self.mem[(a + k) & M32] = (v >> 8 * k) & 255

    def fetch(self): return self.ld(self.pc, 4) if self.pc < self.code_end else 0x13

    def step(self):
        i = self.fetch()
        op, rd, f3, rs1, rs2, f7 = i & 127, i >> 7 & 31, i >> 12 & 7, i >> 15 & 31, i >> 20 & 31, i >> 25
        a, b = self.x[rs1], self.x[rs2]
        imm_i = sx(i >> 20, 12)
        imm_s = sx((i >> 25) << 5 | (i >> 7 & 31), 12)
        imm_b = sx((i >> 31) << 12 | (i >> 7 & 1) << 11 | (i >> 25 & 63) << 5 | (i >> 8 & 15) << 1, 13)
        imm_j = sx((i >> 31) << 20 | (i >> 12 & 255) << 12 | (i >> 20 & 1) << 11 | (i >> 21 & 1023) << 1, 21)
        imm_u = i & 0xFFFFF000
        nxt, w = (self.pc + 4) & M32, None
        if op == 0x33:
            w = self.alu_r(f7, f3, a, b)
        elif op == 0x13:
            sh = rs2
            w = self.alu_i(f3, f7, a, imm_i & M32, sh)
        elif op == 0x03:
            ad = (a + imm_i) & M32
            n = {0: 1, 1: 2, 2: 4, 4: 1, 5: 2}[f3]
            v = self.ld(ad, n)
            w = (sx(v, 8 * n) & M32) if f3 < 3 else v
        elif op == 0x23:
            self.st((a + imm_s) & M32, b, {0: 1, 1: 2, 2: 4}[f3])
        elif op == 0x63:
            t = {0: a == b, 1: a != b, 4: s32(a) < s32(b), 5: s32(a) >= s32(b),
                 6: a < b, 7: a >= b}.get(f3)
            if t is None: self.halted = "illegal"; return
            if t: nxt = (self.pc + imm_b) & M32
        elif op == 0x6F:
            w, nxt = nxt, (self.pc + imm_j) & M32
        elif op == 0x67:
            w, nxt = nxt, (a + imm_i) & M32 & ~1
        elif op == 0x37:
            w = imm_u
        elif op == 0x17:
            w = (self.pc + imm_u) & M32
        elif op == 0x0F:
            pass
        elif op == 0x73:
            self.halted = "ecall"; return
        else:
            self.halted = "illegal"; return
        if w is not None and rd:
            self.x[rd] = w & M32
        self.pc = nxt
        self.steps += 1

    @staticmethod
    def alu_i(f3, f7, a, imm, sh):
        if f3 == 1: return (a << sh) & M32
        if f3 == 5: return (s32(a) >> sh) & M32 if f7 & 0x20 else a >> sh
        return Ref.alu_r(0, f3, a, imm)

    @staticmethod
    def alu_r(f7, f3, a, b):
        if f7 == 1:
            sa, sb = s32(a), s32(b)
            if f3 == 0: return (a * b) & M32
            if f3 == 1: return (sa * sb >> 32) & M32
            if f3 == 2: return (sa * b >> 32) & M32
            if f3 == 3: return (a * b >> 32) & M32
            if f3 == 4:
                if b == 0: return M32
                if sa == -(1 << 31) and sb == -1: return a
                q = abs(sa) // abs(sb); return (-q if (sa < 0) != (sb < 0) else q) & M32
            if f3 == 5: return M32 if b == 0 else a // b
            if f3 == 6:
                if b == 0: return a
                if sa == -(1 << 31) and sb == -1: return 0
                r = abs(sa) % abs(sb); return (-r if sa < 0 else r) & M32
            return a if b == 0 else a % b
        sh = b & 31
        return {0: (a - b if f7 & 0x20 else a + b) & M32, 1: (a << sh) & M32,
                2: int(s32(a) < s32(b)), 3: int(a < b), 4: a ^ b,
                5: ((s32(a) >> sh) & M32) if f7 & 0x20 else a >> sh, 6: a | b, 7: a & b}[f3]

    def run(self, max_steps=100_000):
        while not self.halted and self.steps < max_steps:
            self.step()
        return self
