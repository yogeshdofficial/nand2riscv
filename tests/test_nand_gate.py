# [ch1.5.0 core] NAND, the primitive everything else is built from
import cocotb
from rvt import comb

TOP = "nand_gate"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1}, lambda a, b: {"y": 1 ^ (a & b)})
