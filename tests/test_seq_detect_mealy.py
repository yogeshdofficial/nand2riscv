# [ch3.4.2 optional] Mealy FSM (1101 detector)
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer
from rvt import Check, RNG

TOP = "seq_detect_mealy"


@cocotb.test()
async def detects_1101_same_cycle(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    dut.rst.value, dut.a.value = 1, 0
    await FallingEdge(dut.clk); await FallingEdge(dut.clk)
    dut.rst.value = 0
    bits = [1, 1, 0, 1, 1, 0, 1] + [RNG.getrandbits(1) for _ in range(300)]
    hist = []
    for b in bits:
        dut.a.value = b
        await Timer(1, unit="ns")                        # output reacts to the input before the edge
        ck.eq(int(dut.y.value), int((hist + [b])[-4:] == [1, 1, 0, 1]), f"while bit #{len(hist)+1} is applied")
        await FallingEdge(dut.clk)
        hist.append(b)
    ck.done()
