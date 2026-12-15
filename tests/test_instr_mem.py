# [ch5.5.1 core] ROM / instruction memory
import cocotb
from cocotb.triggers import Timer
from rvt import Check, RNG

TOP = "instr_mem"


@cocotb.test()
async def imem(dut):
    ck = Check()
    words = [RNG.getrandbits(32) for _ in range(16)]
    for i, w in enumerate(words):
        dut.mem[i].value = w
    for i, w in enumerate(words):
        dut.addr.value = 4 * i
        await Timer(1, unit="ns")
        ck.eq(int(dut.rd.value), w, f"word {i} at byte address {4*i:#x}")
    dut.addr.value = 0x7C                                # untouched slot resets to nop
    await Timer(1, unit="ns")
    ck.eq(int(dut.rd.value), 0x13, "empty memory reads as nop")
    ck.done()
