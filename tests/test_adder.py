# [ch5.2.4 core] Adder with carry in/out (behavioural, fast)
import cocotb
from cocotb.triggers import Timer
from rvt import Check, interesting, M

TOP = "adder"


@cocotb.test()
async def adder(dut):
    ck = Check()
    for a in interesting():
        for b in interesting(n=6):
            for cin in (0, 1):
                dut.a.value, dut.b.value, dut.cin.value = a, b, cin
                await Timer(1, unit="ns")
                t = a + b + cin
                ck.eq(int(dut.y.value), t & M, f"sum {a:#x}+{b:#x}+{cin}")
                ck.eq(int(dut.cout.value), t >> 32, f"cout {a:#x}+{b:#x}+{cin}")
    ck.done()
