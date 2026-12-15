# [ch1.5.12 optional] 3-input NOR gate
import cocotb
from rvt import comb

TOP = "nor3_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1, "c": 1}, lambda a, b, c: {"y": 1 ^ (a | b | c)})
