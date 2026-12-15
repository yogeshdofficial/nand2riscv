# [ch1.5.3 optional] 16-bit AND (And16)
import cocotb
from rvt import comb

TOP = "and_gate"
PARAMS = {"W": 16}


@cocotb.test()
async def sixteen_bits(dut):
    await comb(dut, {'a': 16, 'b': 16}, lambda a, b: {'y': a & b}, samples=500)
