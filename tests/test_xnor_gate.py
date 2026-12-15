# [ch1.5.8 optional] XNOR gate
import cocotb
from rvt import comb

TOP = "xnor_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1}, lambda a, b: {"y": 1 ^ (a ^ b)})
