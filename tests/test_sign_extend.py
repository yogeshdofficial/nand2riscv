# [ch4.1.3 optional] Sign extension
import cocotb
from rvt import comb

TOP = "sign_extend"


@cocotb.test()
async def extend(dut):
    await comb(dut, {"a": 12}, lambda a: {"y": (a - 4096 if a >> 11 else a) & 0xFFFFFFFF})
