# [ch2.8.1 optional] 16-bit 2:1 mux (Mux16)
import cocotb
from rvt import comb

TOP = "mux2"
PARAMS = {"W": 16}


@cocotb.test()
async def sixteen_bits(dut):
    await comb(dut, {'d0': 16, 'd1': 16, 's': 1}, lambda d0, d1, s: {'y': d1 if s else d0}, samples=500)
