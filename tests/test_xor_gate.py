# [ch1.5.5 core] XOR gate
import cocotb
from rvt import comb

TOP = "xor_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1}, lambda a, b: {"y": a ^ b})
