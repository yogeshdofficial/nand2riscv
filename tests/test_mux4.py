# [ch2.8.2 core] 4:1 multiplexer
import cocotb
from cocotb.triggers import Timer
from rvt import Check, interesting

TOP = "mux4"


@cocotb.test()
async def mux4(dut):
    ck = Check()
    for _ in range(60):
        d = [interesting(n=1)[-1] for _ in range(4)]
        for s in range(4):
            for i in range(4):
                getattr(dut, f"d{i}").value = d[i]
            dut.s.value = s
            await Timer(1, unit="ns")
            ck.eq(int(dut.y.value), d[s], f"s={s} d={[hex(x) for x in d]}")
    ck.done()
