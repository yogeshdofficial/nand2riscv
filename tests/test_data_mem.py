# [ch5.5.2 core] RAM / data memory with byte enables
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer
from rvt import Check, RNG

TOP = "data_mem"


@cocotb.test()
async def dmem(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    model = [0] * 64
    dut.we.value = 0
    for _ in range(300):
        i, be, wd, we = RNG.randrange(64), RNG.randrange(16), RNG.getrandbits(32), RNG.getrandbits(1)
        dut.addr.value, dut.be.value, dut.wd.value, dut.we.value = 4 * i, be, wd, we
        await Timer(1, unit="ns")
        ck.eq(int(dut.rd.value), model[i], f"read word {i} before write")
        await FallingEdge(dut.clk)
        if we:
            for b in range(4):
                if be >> b & 1:
                    model[i] = model[i] & ~(255 << 8 * b) | (wd >> 8 * b & 255) << 8 * b
        ck.eq(int(dut.rd.value), model[i], f"word {i} after write be={be:04b} we={we}")
    ck.done()
