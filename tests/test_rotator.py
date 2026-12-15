# [ch5.2.11 optional] Rotator
import cocotb
from rvt import comb, M

TOP = "rotator"


def model(a, sh, dir):
    r = sh if dir == 0 else (32 - sh) % 32
    return {"y": ((a << r) | (a >> (32 - r))) & M if r else a}


@cocotb.test()
async def rotate(dut):
    await comb(dut, {"a": 32, "sh": 5, "dir": 1}, model, samples=800)
