# [ch2.6.1 optional] Tristate buffer
import cocotb
from cocotb.triggers import Timer
from rvt import Check

TOP = "tristate_buf"


@cocotb.test()
async def drives_or_floats(dut):
    ck = Check()
    for a in (0, 1):
        for en in (0, 1):
            dut.a.value, dut.en.value = a, en
            await Timer(1, unit="ns")
            ck.eq(str(dut.y.value).lower(), str(a) if en else "z", f"a={a} en={en}")
    ck.done()
