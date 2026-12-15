# [ch2.8.5 optional] Priority circuit
import cocotb
from rvt import comb

TOP = "priority_circuit"


@cocotb.test()
async def highest_wins(dut):
    await comb(dut, {"req": 8}, lambda req: {"grant": (1 << (req.bit_length() - 1)) if req else 0, "valid": int(req != 0)})
