# [ch5.2.13 optional] Array multiplier (8x8)
import cocotb
from rvt import comb

TOP = "mul_array"


@cocotb.test()
async def products(dut):
    await comb(dut, {"a": 8, "b": 8}, lambda a, b: {"p": a * b}, samples=1500)
