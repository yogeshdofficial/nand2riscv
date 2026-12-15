# [ch5.2.14 optional] Sequential shift-and-add multiplier
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge
from rvt import Check, interesting

TOP = "mul_seq"


@cocotb.test()
async def products_in_32_cycles(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    dut.rst.value, dut.start.value = 1, 0
    await FallingEdge(dut.clk)
    dut.rst.value = 0
    for a in interesting(n=6):
        for b in interesting(n=3):
            dut.a.value, dut.b.value, dut.start.value = a, b, 1
            await FallingEdge(dut.clk)
            dut.start.value = 0
            cycles = 0
            while not int(dut.done.value) and cycles < 40:
                await FallingEdge(dut.clk); cycles += 1
            ck.eq(int(dut.p.value), a * b, f"{a:#x} * {b:#x}")
            ck.eq(cycles, 32, "finishes after exactly 32 cycles")
            await FallingEdge(dut.clk)
    ck.done()
