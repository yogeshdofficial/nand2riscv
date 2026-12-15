# [ch1.5.1 optional] Buffer gate
import cocotb
from rvt import comb

TOP = "buf_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1}, lambda a: {"y": a})
