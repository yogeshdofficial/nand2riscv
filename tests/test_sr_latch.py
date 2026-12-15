# [ch3.2.1 optional] SR latch
import cocotb
from cocotb.triggers import Timer
from rvt import Check

TOP = "sr_latch"


@cocotb.test()
async def set_reset_hold(dut):
    ck = Check()
    for s, r, q, what in [(0, 1, 0, "reset"), (0, 0, 0, "hold 0"), (1, 0, 1, "set"), (0, 0, 1, "hold 1"),
                          (0, 1, 0, "reset again"), (1, 0, 1, "set again")]:
        dut.s.value, dut.r.value = s, r
        await Timer(1, unit="ns")
        ck.eq((int(dut.q.value), int(dut.qn.value)), (q, 1 - q), f"{what} (s={s} r={r}) -> (q, qn)")
    ck.done()
