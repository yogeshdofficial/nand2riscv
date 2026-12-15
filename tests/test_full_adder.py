# [ch5.2.2 optional] Full adder
import cocotb
from rvt import comb

TOP = "full_adder"


@cocotb.test()
async def truth_table(dut):
    await comb(dut, {"a": 1, "b": 1, "cin": 1}, lambda a, b, cin: {"s": (a + b + cin) & 1, "cout": (a + b + cin) >> 1})
