# [ch3.2.4 core] D flip-flop, enable + synchronous reset (PC register)
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, FallingEdge
from rvt import Check, interesting

TOP = "dff_en_rst"


@cocotb.test()
async def flopenr(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    dut.rst.value, dut.en.value, dut.d.value = 1, 1, 7
    await RisingEdge(dut.clk); await FallingEdge(dut.clk)
    ck.eq(int(dut.q.value), 0, "reset clears q")
    dut.rst.value = 0
    held = 0
    for v in interesting(n=12):
        en = int(v & 1)
        dut.en.value, dut.d.value = en, v
        await FallingEdge(dut.clk)
        held = v if en else held
        ck.eq(int(dut.q.value), held, f"en={en} d={v:#x}")
    ck.done()
