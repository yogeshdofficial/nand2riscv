# [ch5.2.8 core] Comparator: eq / signed lt / unsigned ltu
import cocotb
from cocotb.triggers import Timer
from rvt import Check, interesting

TOP = "comparator"
s = lambda x: x - (1 << 32) if x >> 31 else x


@cocotb.test()
async def cmp(dut):
    ck = Check()
    for a in interesting():
        for b in interesting(n=6) + [a]:
            dut.a.value, dut.b.value = a, b
            await Timer(1, unit="ns")
            got = (int(dut.eq.value), int(dut.lt.value), int(dut.ltu.value))
            ck.eq(got, (int(a == b), int(s(a) < s(b)), int(a < b)), f"(eq,lt,ltu) a={a:#x} b={b:#x}")
    ck.done()
