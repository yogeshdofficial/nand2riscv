# [ch3.2.3 optional] D flip-flop
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer
from rvt import Check, RNG

TOP = "dff"


@cocotb.test()
async def samples_on_rising_edge(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    dut.d.value = 0
    await FallingEdge(dut.clk)
    held = 0
    for _ in range(30):
        v = RNG.getrandbits(1)
        dut.d.value = v
        await Timer(1, unit="ns")                        # d changes between edges: q must not follow
        ck.eq(int(dut.q.value), held, "q holds until the clock edge")
        await FallingEdge(dut.clk)
        ck.eq(int(dut.q.value), v, "q takes d after the edge")
        held = v
    ck.done()
