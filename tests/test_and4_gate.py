# [ch1.5.13 optional] 4-input AND gate
import cocotb
from rvt import comb

TOP = "and4_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1, "c": 1, "d": 1}, lambda a, b, c, d: {"y": a & b & c & d})
