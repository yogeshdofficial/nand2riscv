# [ch7.3.1 core] Immediate extender (I S B J U)
import cocotb
from cocotb.triggers import Timer
from rvt import Check, RNG, M
from rvasm import enc_i, enc_s, enc_b, enc_u, enc_j

TOP = "imm_gen"


@cocotb.test()
async def extend(dut):
    """Encode a known immediate with the assembler's encoders, expect it back sign-extended."""
    ck = Check()
    cases = []
    for imm in [0, 1, -1, 2047, -2048] + [RNG.randrange(-2048, 2048) for _ in range(40)]:
        cases += [(0, enc_i(imm, 5, 0, 3, 0x13), imm), (1, enc_s(imm, 5, 6, 2, 0x23), imm)]
    for imm in [0, 2, -2, 4094, -4096] + [RNG.randrange(-2048, 2048) * 2 for _ in range(40)]:
        cases.append((2, enc_b(imm, 1, 2, 0, 0x63), imm))
    for imm in [0, 2, -2, 0xFFFFE, -0x100000] + [RNG.randrange(-(1 << 19), 1 << 19) * 2 for _ in range(40)]:
        cases.append((3, enc_j(imm, 1, 0x6F), imm))
    for imm in [0, 1, 0xFFFFF, 0x80000] + [RNG.getrandbits(20) for _ in range(40)]:
        cases.append((4, enc_u(imm, 1, 0x37), imm << 12))
    names = "I S B J U".split()
    for src, word, imm in cases:
        dut.instr.value, dut.src.value = word >> 7, src
        await Timer(1, unit="ns")
        ck.eq(int(dut.imm.value), imm & M, f"{names[src]}-imm of {word:#010x}")
    ck.done()
