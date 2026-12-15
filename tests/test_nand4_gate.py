# [ch1.5.15 optional] 4-input NAND gate
import cocotb
from rvt import comb

TOP = "nand4_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1, "c": 1, "d": 1}, lambda a, b, c, d: {"y": 1 ^ (a & b & c & d)})
