# [ch1.5.3 core] AND gate
import cocotb
from rvt import comb

TOP = "and_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1}, lambda a, b: {"y": a & b})
