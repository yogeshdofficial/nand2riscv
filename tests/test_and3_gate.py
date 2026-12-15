# [ch1.5.9 optional] 3-input AND gate
import cocotb
from rvt import comb

TOP = "and3_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1, "c": 1}, lambda a, b, c: {"y": a & b & c})
