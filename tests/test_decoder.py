# [ch2.8.4 optional] N:2^N decoder
import cocotb
from rvt import comb

TOP = "decoder"


@cocotb.test()
async def one_hot(dut):
    await comb(dut, {"a": 3, "en": 1}, lambda a, en: {"y": (1 << a) if en else 0})
