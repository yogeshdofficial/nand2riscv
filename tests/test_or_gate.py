# [ch1.5.4 core] OR gate
import cocotb
from rvt import comb

TOP = "or_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1}, lambda a, b: {"y": a | b})
