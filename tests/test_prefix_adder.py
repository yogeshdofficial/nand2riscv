# [ch5.2.6 optional] Prefix (Kogge-Stone) adder
import cocotb
from rvt import comb

TOP = "prefix_adder"


@cocotb.test()
async def adds_like_the_operator(dut):
    def model(a, b, cin):
        t = a + b + cin
        return {"y": t & 0xFFFFFFFF, "cout": t >> 32}
    await comb(dut, {"a": 32, "b": 32, "cin": 1}, model, samples=600)
