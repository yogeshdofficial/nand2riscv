# [ch5.2.10 core] Barrel shifter
import cocotb
from rvt import comb, M

TOP = "shifter"
s32 = lambda x: x - (1 << 32) if x >> 31 else x


def model(a, sh, op):
    return {"y": ((a << sh) & M) if op == 0 else ((s32(a) >> sh) & M) if op == 2 else a >> sh}


@cocotb.test()
async def sll_srl_sra(dut):
    await comb(dut, {"a": 32, "sh": 5, "op": 2}, model, samples=1500)
