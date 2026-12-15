# [ch1.5.11 optional] 3-input NAND gate
import cocotb
from rvt import comb

TOP = "nand3_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1, "c": 1}, lambda a, b, c: {"y": 1 ^ (a & b & c)})
