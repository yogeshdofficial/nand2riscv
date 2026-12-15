# [ch2.8.6 optional] Seven-segment decoder
import cocotb
from rvt import comb

TOP = "seg7_decoder"
ROWS = ["1111110", "0110000", "1101101", "1111001", "0110011", "1011011", "1011111", "1110000",
        "1111111", "1111011", "1110111", "0011111", "1001110", "0111101", "1001111", "1000111"]


@cocotb.test()
async def hex_digits(dut):
    await comb(dut, {"d": 4}, lambda d: {"seg": int(ROWS[d], 2)})
