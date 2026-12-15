# [ch7.3.4 core] Load unit (LB LH LW LBU LHU)
import cocotb
from cocotb.triggers import Timer
from rvt import Check, interesting, M

TOP = "load_unit"


def ext(v, bits, signed):
    v &= (1 << bits) - 1
    return (v - (1 << bits) if signed and v >> (bits - 1) else v) & M


@cocotb.test()
async def load_unit(dut):
    ck = Check()
    for f3, name, bits, signed in ((0, "LB", 8, 1), (1, "LH", 16, 1), (2, "LW", 32, 0), (4, "LBU", 8, 0), (5, "LHU", 16, 0)):
        for off in range(0, 4, bits // 8):
            for w in interesting(n=10):
                dut.f3.value, dut.off.value, dut.word.value = f3, off, w
                await Timer(1, unit="ns")
                ck.eq(int(dut.y.value), ext(w >> 8 * off, bits, signed), f"{name} off={off} word={w:#010x}")
    ck.done()
