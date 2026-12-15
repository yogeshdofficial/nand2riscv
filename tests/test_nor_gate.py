# [ch1.5.7 optional] NOR gate
import cocotb
from rvt import comb

TOP = "nor_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1}, lambda a, b: {"y": 1 ^ (a | b)})
