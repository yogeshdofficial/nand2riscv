# [ch5.2.3 optional] 16-bit ripple adder (Add16)
import cocotb
from rvt import comb

TOP = "ripple_adder"
PARAMS = {"N": 16}


@cocotb.test()
async def sixteen_bits(dut):
    await comb(dut, {'a': 16, 'b': 16, 'cin': 1}, lambda a, b, cin: {'y': (a + b + cin) & 0xFFFF, 'cout': (a + b + cin) >> 16}, samples=500)
