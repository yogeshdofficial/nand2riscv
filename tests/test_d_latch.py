# [ch3.2.2 optional] D latch
import cocotb
from cocotb.triggers import Timer
from rvt import Check

TOP = "d_latch"


@cocotb.test()
async def transparent_then_hold(dut):
    ck = Check()
    for en, d, q, what in [(1, 1, 1, "transparent"), (0, 0, 1, "holds 1 while d falls"), (0, 1, 1, "still holds"),
                           (1, 0, 0, "transparent again"), (0, 1, 0, "holds 0 while d rises")]:
        dut.en.value, dut.d.value = en, d
        await Timer(1, unit="ns")
        ck.eq(int(dut.q.value), q, f"{what} (en={en} d={d})")
    ck.done()
