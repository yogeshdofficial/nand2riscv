# [ch3.2.5 core] D flip-flop, synchronous reset
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge
from rvt import Check, interesting

TOP = "dff_rst"


@cocotb.test()
async def flopr(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    dut.rst.value, dut.d.value = 1, 0xFFFF
    await RisingEdge(dut.clk); await FallingEdge(dut.clk)
    ck.eq(int(dut.q.value), 0, "reset clears q")
    dut.rst.value = 0
    for v in interesting(n=10):
        dut.d.value = v
        await FallingEdge(dut.clk)           # d sampled on the rising edge in between
        ck.eq(int(dut.q.value), v, "q follows d after clock")
    dut.d.value = 0x1234
    await FallingEdge(dut.clk)
    dut.rst.value = 1
    await FallingEdge(dut.clk)
    ck.eq(int(dut.q.value), 0, "sync reset wins over d")
    ck.done()
