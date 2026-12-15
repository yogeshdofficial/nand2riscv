# [ch5.2.20 core] RV32M multiply/divide (behavioural)
import cocotb
from cocotb.triggers import Timer
from rvt import Check, interesting
from rvref import Ref

TOP = "mul_div"
NAMES = "MUL MULH MULHSU MULHU DIV DIVU REM REMU".split()
EDGE = [(0x80000000, 0xFFFFFFFF), (0x80000000, 1), (5, 0), (0, 0), (0xFFFFFFFF, 0), (7, 2),
        (0xFFFFFFF9, 2), (7, 0xFFFFFFFE), (0xFFFFFFF9, 0xFFFFFFFE), (0xFFFFFFFF, 0xFFFFFFFF)]


@cocotb.test()
async def muldiv(dut):
    ck = Check()
    pairs = EDGE + [(a, b) for a in interesting(n=14) for b in interesting(n=5)]
    for f3, name in enumerate(NAMES):
        for a, b in pairs:
            dut.a.value, dut.b.value, dut.f3.value = a, b, f3
            await Timer(1, unit="ns")
            ck.eq(int(dut.y.value), Ref.alu_r(1, f3, a, b), f"{name} a={a:#x} b={b:#x}")
    ck.done()
