# [ch2.8.3 optional] 8:1 multiplexer
import cocotb
from cocotb.triggers import Timer
from rvt import Check, RNG

TOP = "mux8"


@cocotb.test()
async def mux8(dut):
    ck = Check()
    for _ in range(40):
        d = [RNG.getrandbits(32) for _ in range(8)]
        for i, v in enumerate(d):
            getattr(dut, f"d{i}").value = v
        for s in range(8):
            dut.s.value = s
            await Timer(1, unit="ns")
            ck.eq(int(dut.y.value), d[s], f"s={s}")
    ck.done()
