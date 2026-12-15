# [ch3.2.6 optional] Flip-flop with asynchronous reset
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer
from rvt import Check

TOP = "dff_arst"


@cocotb.test()
async def reset_without_clock(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    dut.rst.value, dut.d.value = 0, 0xABCD
    await FallingEdge(dut.clk)
    ck.eq(int(dut.q.value), 0xABCD, "loads d")
    await Timer(1, unit="ns")                            # mid-cycle, no clock edge
    dut.rst.value = 1
    await Timer(1, unit="ns")
    ck.eq(int(dut.q.value), 0, "async reset clears q immediately")
    ck.done()
