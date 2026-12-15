# [ch4.1.2 optional] Reduction operators
import cocotb
from rvt import comb

TOP = "reduce_ops"


@cocotb.test()
async def reductions(dut):
    await comb(dut, {"a": 32}, lambda a: {"and_r": int(a == 0xFFFFFFFF), "or_r": int(a != 0),
                                          "xor_r": bin(a).count("1") & 1, "nor_r": int(a == 0)})
