# [ch2.8.7 optional] 1:2 demultiplexer
import cocotb
from rvt import comb

TOP = "dmux2"


@cocotb.test()
async def routes(dut):
    await comb(dut, {"d": 1, "s": 1}, lambda d, s: {"y0": d & (1 - s), "y1": d & s})
