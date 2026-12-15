# [ch5.4.2 optional] Shift register
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge
from rvt import Check, RNG

TOP = "shift_reg"


@cocotb.test()
async def shift_and_load(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    dut.rst.value, dut.load.value, dut.sin.value, dut.d.value = 1, 0, 0, 0
    await FallingEdge(dut.clk)
    dut.rst.value = 0
    q = 0
    for _ in range(200):
        load, d, sin = RNG.getrandbits(1) & RNG.getrandbits(1), RNG.getrandbits(8), RNG.getrandbits(1)
        dut.load.value, dut.d.value, dut.sin.value = load, d, sin
        await FallingEdge(dut.clk)
        q = d if load else ((q << 1) | sin) & 255
        ck.eq(int(dut.q.value), q, "q")
        ck.eq(int(dut.sout.value), q >> 7, "serial out = MSB")
    ck.done()
