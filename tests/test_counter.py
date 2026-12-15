# [ch5.4.1 optional] Counter
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge
from rvt import Check, RNG

TOP = "counter"


@cocotb.test()
async def counts_when_enabled(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    dut.rst.value, dut.en.value = 1, 0
    await FallingEdge(dut.clk)
    ck.eq(int(dut.q.value), 0, "reset")
    dut.rst.value = 0
    want = 0
    for _ in range(600):                                 # long enough to wrap the 8-bit counter
        en = int(RNG.random() < .8)
        dut.en.value = en
        await FallingEdge(dut.clk)
        want = (want + en) & 255
        ck.eq(int(dut.q.value), want, "count")
    ck.done()
