# [ch2.8.1 core] 2:1 mux, plain-operator variant (GATES=0) must behave identically
import cocotb
from rvt import comb

TOP = "mux2"
PARAMS = {"W": 8, "GATES": 0}


@cocotb.test()
async def same_behaviour(dut):
    await comb(dut, {"d0": 8, "d1": 8, "s": 1}, lambda d0, d1, s: {"y": d1 if s else d0}, samples=300)
