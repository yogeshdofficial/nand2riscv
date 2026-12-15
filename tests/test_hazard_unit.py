# [ch7.5.1 optional] Hazard unit: forwarding + load-use stall
import cocotb
from cocotb.triggers import Timer
from rvt import Check, RNG

TOP = "hazard_unit"


@cocotb.test()
async def forwarding_and_stall(dut):
    ck = Check()
    for _ in range(1500):
        v = {k: RNG.randrange(4) for k in ("id_rs1", "id_rs2", "ex_rs1", "ex_rs2", "ex_rd", "mem_rd", "wb_rd")}
        v |= {k: RNG.getrandbits(1) for k in ("ex_load", "mem_rw", "wb_rw")}
        for k, x in v.items():
            getattr(dut, k).value = x
        await Timer(1, unit="ns")
        def fwd(rs):
            if v["mem_rw"] and v["mem_rd"] and v["mem_rd"] == rs: return 2
            if v["wb_rw"] and v["wb_rd"] and v["wb_rd"] == rs: return 1
            return 0
        stall = int(v["ex_load"] and v["ex_rd"] != 0 and v["ex_rd"] in (v["id_rs1"], v["id_rs2"]))
        ck.eq((int(dut.fwd_a.value), int(dut.fwd_b.value), int(dut.stall.value)),
              (fwd(v["ex_rs1"]), fwd(v["ex_rs2"]), stall), f"inputs {v}")
    ck.done()
