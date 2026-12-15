# [ch3.4.1 optional] Moore FSM (1101 detector)
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge
from rvt import Check, RNG

TOP = "seq_detect_moore"


@cocotb.test()
async def detects_1101(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    dut.rst.value, dut.a.value = 1, 0
    await FallingEdge(dut.clk); await FallingEdge(dut.clk)
    dut.rst.value = 0
    bits = [1, 1, 0, 1, 1, 0, 1] + [RNG.getrandbits(1) for _ in range(300)]
    hist = []
    for b in bits:
        dut.a.value = b
        await FallingEdge(dut.clk)
        hist.append(b)
        ck.eq(int(dut.y.value), int(hist[-4:] == [1, 1, 0, 1]), f"after bit #{len(hist)}")
    ck.done()
