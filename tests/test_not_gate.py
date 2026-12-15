# [ch1.5.2 core] NOT (inverter) gate
import cocotb
from rvt import comb

TOP = "not_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1}, lambda a: {"y": 1 ^ a})
