# [ch5.2.5 optional] Carry-lookahead adder
import cocotb
from rvt import comb

TOP = "cla_adder"


@cocotb.test()
async def adds_like_the_operator(dut):
    def model(a, b, cin):
        t = a + b + cin
        return {"y": t & 0xFFFFFFFF, "cout": t >> 32}
    await comb(dut, {"a": 32, "b": 32, "cin": 1}, model, samples=600)
