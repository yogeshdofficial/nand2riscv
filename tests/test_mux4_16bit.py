# [ch2.8.2 optional] 16-bit 4:1 mux (Mux4Way16)
import cocotb
from rvt import comb

TOP = "mux4"
PARAMS = {"W": 16}


@cocotb.test()
async def sixteen_bits(dut):
    await comb(dut, {'d0': 16, 'd1': 16, 'd2': 16, 'd3': 16, 's': 2}, lambda d0, d1, d2, d3, s: {'y': [d0, d1, d2, d3][s]}, samples=500)
