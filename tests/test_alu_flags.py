# [ch5.2.9 optional] Book ALU with N Z C V flags
import cocotb
from rvt import comb, M

TOP = "alu_flags"


def model(a, b, ctrl):
    sub = ctrl & 1
    bb = (~b & M) if sub else b
    t = a + bb + sub
    s = t & M
    ovf = (~(a ^ bb) & (a ^ s)) >> 31 & 1
    arith = ctrl in (0, 1, 5)
    y = {0: s, 1: s, 2: a & b, 3: a | b, 5: (s >> 31) ^ ovf}.get(ctrl, 0)
    return {"y": y, "n": y >> 31, "z": int(y == 0), "c": (t >> 32) if arith else 0, "v": ovf if arith else 0}


@cocotb.test()
async def alu_with_flags(dut):
    await comb(dut, {"a": 32, "b": 32, "ctrl": 3}, model, samples=1200)
