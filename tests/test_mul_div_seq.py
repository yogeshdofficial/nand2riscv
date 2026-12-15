# [ch5.2.19 optional] RV32M on the sequential units
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge
from rvt import Check, interesting
from rvref import Ref

TOP = "mul_div_seq"
EDGE = [(0x80000000, 0xFFFFFFFF), (0x80000000, 1), (5, 0), (0, 0), (0xFFFFFFFF, 0), (7, 2),
        (0xFFFFFFF9, 2), (7, 0xFFFFFFFE), (0xFFFFFFF9, 0xFFFFFFFE), (0xFFFFFFFF, 0xFFFFFFFF)]


@cocotb.test()
async def all_eight_ops(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    dut.rst.value, dut.start.value = 1, 0
    await FallingEdge(dut.clk)
    dut.rst.value = 0
    pairs = EDGE + [(a, b) for a in interesting(n=4) for b in interesting(n=2)]
    for f3 in range(8):
        for a, b in pairs:
            dut.a.value, dut.b.value, dut.f3.value, dut.start.value = a, b, f3, 1
            await FallingEdge(dut.clk)
            dut.start.value = 0
            n = 0
            while not int(dut.done.value) and n < 80:
                await FallingEdge(dut.clk); n += 1
            ck.eq(int(dut.y.value), Ref.alu_r(1, f3, a, b), f"f3={f3} a={a:#x} b={b:#x}")
            await FallingEdge(dut.clk)
    ck.done()
