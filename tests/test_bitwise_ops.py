# [ch4.1.1 optional] Bitwise operators on W-bit buses (all gates at once)
import cocotb
from cocotb.triggers import Timer
from rvt import Check, interesting, M

TOP = "bitwise_ops"


@cocotb.test()
async def gates(dut):
    ck = Check()
    for a in interesting():
        for b in interesting(n=4):
            dut.a.value, dut.b.value = a, b
            await Timer(1, unit="ns")
            for pin, want in [("y_not", ~a), ("y_and", a & b), ("y_or", a | b), ("y_xor", a ^ b),
                              ("y_nand", ~(a & b)), ("y_nor", ~(a | b)), ("y_xnor", ~(a ^ b))]:
                ck.eq(int(getattr(dut, pin).value), want & M, f"{pin}(a={a:#x}, b={b:#x})")
    ck.done()
