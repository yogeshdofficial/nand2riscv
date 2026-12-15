# [ch1.5.17 optional] 8-input OR
import cocotb
from rvt import comb

TOP = "or8_gate"


@cocotb.test()
async def any_bit_set(dut):
    await comb(dut, {"a": 8}, lambda a: {"y": int(a != 0)})
