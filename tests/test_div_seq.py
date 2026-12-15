# [ch5.2.15 optional] Sequential restoring divider
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge
from rvt import Check, interesting

TOP = "div_seq"


@cocotb.test()
async def quotient_and_remainder(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    dut.rst.value, dut.start.value = 1, 0
    await FallingEdge(dut.clk)
    dut.rst.value = 0
    for a in interesting(n=6):
        for b in interesting(n=3) + [0]:
            dut.a.value, dut.b.value, dut.start.value = a, b, 1
            await FallingEdge(dut.clk)
            dut.start.value = 0
            n = 0
            while not int(dut.done.value) and n < 40:
                await FallingEdge(dut.clk); n += 1
            wq, wr = (0xFFFFFFFF, a) if b == 0 else (a // b, a % b)
            ck.eq((int(dut.q.value), int(dut.r.value)), (wq, wr), f"{a:#x} / {b:#x} (q, r)")
            await FallingEdge(dut.clk)
    ck.done()
