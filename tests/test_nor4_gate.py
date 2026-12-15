# [ch1.5.16 optional] 4-input NOR gate
import cocotb
from rvt import comb

TOP = "nor4_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1, "c": 1, "d": 1}, lambda a, b, c, d: {"y": 1 ^ (a | b | c | d)})
