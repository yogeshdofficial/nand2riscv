# [ch1.5.2 optional] 16-bit NOT (Not16)
import cocotb
from rvt import comb

TOP = "not_gate"
PARAMS = {"W": 16}


@cocotb.test()
async def sixteen_bits(dut):
    await comb(dut, {'a': 16}, lambda a: {'y': a ^ 0xFFFF}, samples=500)
