# [ch4.1.4 optional] Zero extension
import cocotb
from rvt import comb

TOP = "zero_extend"


@cocotb.test()
async def extend(dut):
    await comb(dut, {"a": 8}, lambda a: {"y": a})
