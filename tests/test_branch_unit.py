# [ch7.3.2 core] Branch condition
import cocotb
from cocotb.triggers import Timer
from rvt import Check, interesting

TOP = "branch_unit"
s = lambda x: x - (1 << 32) if x >> 31 else x
F = {0: ("BEQ", lambda a, b: a == b), 1: ("BNE", lambda a, b: a != b), 4: ("BLT", lambda a, b: s(a) < s(b)),
     5: ("BGE", lambda a, b: s(a) >= s(b)), 6: ("BLTU", lambda a, b: a < b), 7: ("BGEU", lambda a, b: a >= b)}


@cocotb.test()
async def branch(dut):
    ck = Check()
    for f3 in range(8):
        for a in interesting(n=12):
            for b in interesting(n=5) + [a]:
                dut.a.value, dut.b.value, dut.f3.value = a, b, f3
                await Timer(1, unit="ns")
                name, f = F.get(f3, (f"f3={f3} (invalid)", lambda a, b: False))
                ck.eq(int(dut.taken.value), int(f(a, b)), f"{name} a={a:#x} b={b:#x}")
    ck.done()
