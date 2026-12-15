# [ch5.5.3 core] Register file 32x32, x0 = 0
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, Timer
from rvt import Check, RNG, M

TOP = "reg_file"


@cocotb.test()
async def regfile(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    model = [0] * 32
    dut.we.value = 0
    for _ in range(300):
        we, wa, wd = RNG.getrandbits(1), RNG.randrange(32), RNG.getrandbits(32)
        ra1, ra2 = RNG.randrange(32), RNG.randrange(32)
        dut.we.value, dut.wa.value, dut.wd.value, dut.ra1.value, dut.ra2.value = we, wa, wd, ra1, ra2
        await Timer(1, unit="ns")
        ck.eq(int(dut.rd1.value), model[ra1], f"read x{ra1} (async)")
        ck.eq(int(dut.rd2.value), model[ra2], f"read x{ra2} (async)")
        await FallingEdge(dut.clk)
        if we and wa:
            model[wa] = wd
    for r in (0, 5):                                     # x0 stays 0 even when written
        dut.we.value, dut.wa.value, dut.wd.value, dut.ra1.value = 1, 0, M, 0
        await FallingEdge(dut.clk)
        ck.eq(int(dut.rd1.value), 0, "x0 is hardwired to 0")
    ck.done()
