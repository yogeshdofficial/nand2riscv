# [ch5.2.7 core] Adder/subtractor
import cocotb
from rvt import comb, M

TOP = "add_sub"


def model(a, b, sub):
    bb = (~b & M) if sub else b
    t = a + bb + sub
    y = t & M
    return {"y": y, "cout": t >> 32, "ovf": (~(a ^ bb) & (a ^ y)) >> 31 & 1}


@cocotb.test()
async def add_sub_flags(dut):
    await comb(dut, {"a": 32, "b": 32, "sub": 1}, model, samples=800)
