# [ch5.2.12 core] RV32I ALU
import cocotb
from cocotb.triggers import Timer
from rvt import Check, interesting, M

TOP = "alu"
s = lambda x: x - (1 << 32) if x >> 31 else x
OPS = {0: ("ADD", lambda a, b: a + b), 1: ("SUB", lambda a, b: a - b), 2: ("AND", lambda a, b: a & b),
       3: ("OR", lambda a, b: a | b), 4: ("XOR", lambda a, b: a ^ b), 5: ("SLT", lambda a, b: int(s(a) < s(b))),
       6: ("SLTU", lambda a, b: int(a < b)), 7: ("SLL", lambda a, b: a << (b & 31)),
       8: ("SRL", lambda a, b: a >> (b & 31)), 9: ("SRA", lambda a, b: s(a) >> (b & 31))}


@cocotb.test()
async def alu(dut):
    ck = Check()
    shifts = list(range(33)) + [0x20, 0x3F, 0xFFFFFFE1]
    for op, (name, f) in OPS.items():
        for a in interesting():
            for b in (interesting(n=6) + shifts if op >= 7 else interesting(n=6)):
                dut.a.value, dut.b.value, dut.op.value = a, b, op
                await Timer(1, unit="ns")
                want = f(a, b) & M
                ck.eq(int(dut.y.value), want, f"{name} a={a:#x} b={b:#x}")
                ck.eq(int(dut.zero.value), int(want == 0), f"zero flag after {name}")
    ck.done()
