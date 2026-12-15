# [ch5.2.18 optional] Incrementer
import cocotb
from rvt import comb

TOP = "incrementer"


@cocotb.test()
async def plus_one(dut):
    await comb(dut, {"a": 16}, lambda a: {"y": (a + 1) & 0xFFFF, "cout": (a + 1) >> 16}, samples=600)
