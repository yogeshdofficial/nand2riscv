# [ch2.8.1 core] 2:1 multiplexer
import cocotb
from cocotb.triggers import Timer
from rvt import Check, interesting

TOP = "mux2"


@cocotb.test()
async def mux2(dut):
    ck = Check()
    for d0 in interesting(n=8):
        for d1 in interesting(n=8):
            for s in (0, 1):
                dut.d0.value, dut.d1.value, dut.s.value = d0, d1, s
                await Timer(1, unit="ns")
                ck.eq(int(dut.y.value), d1 if s else d0, f"s={s} d0={d0:#x} d1={d1:#x}")
    ck.done()
