# [ch2.8.9 optional] 1:8 demultiplexer
import cocotb
from rvt import comb

TOP = "dmux8"


@cocotb.test()
async def routes(dut):
    await comb(dut, {"d": 1, "s": 3}, lambda d, s: {f"y{i}": d if s == i else 0 for i in range(8)})
