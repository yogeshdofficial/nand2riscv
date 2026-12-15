# [ch2.8.8 optional] 1:4 demultiplexer
import cocotb
from rvt import comb

TOP = "dmux4"


@cocotb.test()
async def routes(dut):
    await comb(dut, {"d": 1, "s": 2}, lambda d, s: {f"y{i}": d if s == i else 0 for i in range(4)})
