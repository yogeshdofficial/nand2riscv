# [ch3.5.1 optional] Two-flop synchronizer
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge
from rvt import Check, RNG

TOP = "synchronizer"


@cocotb.test()
async def two_cycle_delay(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    dut.d.value = 0
    for _ in range(3):
        await FallingEdge(dut.clk)
    seq = [RNG.getrandbits(1) for _ in range(60)]
    for i, v in enumerate(seq):
        dut.d.value = v
        await FallingEdge(dut.clk)
        if i >= 1:
            ck.eq(int(dut.q.value), seq[i - 1], f"q after edge {i} = d from one edge earlier")
    ck.done()
