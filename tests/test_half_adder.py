# [ch5.2.1 optional] Half adder
import cocotb
from rvt import comb

TOP = "half_adder"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1}, lambda a, b: {"s": a ^ b, "cout": a & b})
