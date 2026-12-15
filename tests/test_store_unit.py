# [ch7.3.5 core] Store unit (SB SH SW)
import cocotb
from cocotb.triggers import Timer
from rvt import Check, interesting

TOP = "store_unit"


@cocotb.test()
async def store_unit(dut):
    """Memory image after applying (be, wd) must equal a byte-wise store of the value."""
    ck = Check()
    for f3, n, name in ((0, 1, "SB"), (1, 2, "SH"), (2, 4, "SW")):
        for off in range(4):
            if off % n:
                continue                                  # misaligned accesses are not supported
            for v in interesting(n=8):
                dut.f3.value, dut.off.value, dut.data.value = f3, off, v
                await Timer(1, unit="ns")
                be, wd = int(dut.be.value), int(dut.wd.value)
                want_be = ((1 << n) - 1) << off
                ck.eq(be, want_be, f"{name} off={off} byte enables")
                img = sum((wd >> 8 * b & 255) << 8 * b for b in range(4) if be >> b & 1)
                want = (v & ((1 << 8 * n) - 1)) << 8 * off
                ck.eq(img, want, f"{name} off={off} v={v:#x} stored bytes")
    ck.done()
