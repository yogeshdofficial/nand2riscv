"""Program-level harness shared by test_core / test_pipe: run programs on a SoC and compare every
register and data-memory word with the golden ISA model (rvref.py)."""
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge
from rvasm import assemble
from rvref import Ref
from rvt import Check, RNG

DATA = 0x800                                   # data region (dmem address); code lives in imem at 0


async def run_program(dut, words, max_cycles=20000):
    for i, w in enumerate(words):
        dut.u_imem.mem[i].value = w
    for i in range(len(words), len(words) + 8):
        dut.u_imem.mem[i].value = 0x13
    for i in range(1024):
        dut.u_dmem.mem[i].value = 0
    for i in range(32):                        # fresh machine: reset does not clear the register file
        dut.u_core.u_rf.regs[i].value = 0
    dut.rst.value = 1
    for _ in range(2):
        await FallingEdge(dut.clk)
    dut.rst.value = 0
    for cyc in range(max_cycles):
        await FallingEdge(dut.clk)
        if int(dut.halt.value) or int(dut.illegal.value):
            return cyc
    raise AssertionError(f"no ecall after {max_cycles} cycles (infinite loop?)")


def compare(dut, ref, ck, name):
    for r in range(32):
        ck.eq(int(dut.u_core.u_rf.regs[r].value), ref.x[r], f"{name}: x{r}")
    for w in range(DATA // 4, DATA // 4 + 256):
        ck.eq(int(dut.u_dmem.mem[w].value), ref.ld(4 * w, 4), f"{name}: mem[{4*w:#x}]")
    ck.eq(int(dut.illegal.value), 0, f"{name}: illegal flag")


async def check_asm(dut, name, src, expect=None):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    words = assemble(src + "\n ecall")
    ref = Ref(words).run()
    assert ref.halted == "ecall", f"{name}: reference model did not reach ecall ({ref.halted})"
    ck = Check()
    await run_program(dut, words)
    compare(dut, ref, ck, name)
    for reg, v in (expect or {}).items():      # hand-computed answers guard against a wrong model
        ck.eq(ref.x[reg], v & 0xFFFFFFFF, f"{name}: expected x{reg} (sanity)")
    ck.done()


def random_program(n=70, regs=30):
    """Random RV32IM straight-line code + loads/stores + short forward branches; x31 = data base.
    regs=4 makes almost every instruction depend on the previous ones (hazard stress)."""
    r = RNG
    reg = lambda: f"x{r.randrange(1, regs + 1)}"
    src = [f"li x{i}, {r.getrandbits(32)}" for i in range(1, 31)] + [f"li x31, {DATA}"]
    ops = "add sub sll slt sltu xor srl sra or and mul mulh mulhsu mulhu div divu rem remu".split()
    imm = "addi slti sltiu xori ori andi".split()
    for k in range(n):
        c = r.random()
        if c < .40:   src.append(f"{r.choice(ops)} {reg()},{reg()},{reg()}")
        elif c < .55: src.append(f"{r.choice(imm)} {reg()},{reg()},{r.randrange(-2048, 2048)}")
        elif c < .62: src.append(f"{r.choice(['slli', 'srli', 'srai'])} {reg()},{reg()},{r.randrange(32)}")
        elif c < .68: src.append(f"{r.choice(['lui', 'auipc'])} {reg()},{r.getrandbits(20)}")
        elif c < .80:
            m = r.choice(["sw", "sh", "sb"]); a = {"sw": 4, "sh": 2, "sb": 1}[m]
            src.append(f"{m} {reg()},{r.randrange(0, 0x3F0, a)}(x31)")
        elif c < .90:
            m = r.choice(["lw", "lh", "lhu", "lb", "lbu"]); a = {"lw": 4, "lh": 2, "lhu": 2}.get(m, 1)
            src.append(f"{m} {reg()},{r.randrange(0, 0x3F0, a)}(x31)")
        else:
            src += [f"{r.choice(['beq', 'bne', 'blt', 'bge', 'bltu', 'bgeu'])} {reg()},{reg()},S{k}",
                    f"addi {reg()},{reg()},{r.randrange(-9, 9)}", f"xor {reg()},{reg()},{reg()}", f"S{k}:"]
    return "\n".join(src)


async def random_vs_reference(dut, count=25, regs=30):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    ck = Check()
    for i in range(count):
        words = assemble(random_program(regs=regs) + "\n ecall")
        ref = Ref(words).run()
        await run_program(dut, words)
        compare(dut, ref, ck, f"random#{i}")
    ck.done()


_VALS = [9, -4, 7, 0, 22, -15, 3, 8]
_INIT = "; ".join(f"li t0,{v}; sw t0,{4*i}(s0)" for i, v in enumerate(_VALS))

# name -> (assembly, {register: hand-computed value})
PROGRAMS = {
    "arithmetic_and_logic": ("""
        li a0, 1234567; li a1, -98765
        add t0,a0,a1; sub t1,a0,a1; and t2,a0,a1; or t3,a0,a1; xor t4,a0,a1
        slt t5,a1,a0; sltu t6,a1,a0; sll s2,a0,a1; srl s3,a1,a0; sra s4,a1,a0
        addi s5,a0,-2048; andi s6,a1,0x7ff; ori s7,a0,-1; xori s8,a1,0x555
        slti s9,a1,0; sltiu s10,a1,-1; slli s11,a0,31; srli a2,a1,4; srai a3,a1,4
        lui a4,0xABCDE; auipc a5,3; li a6,0x12345678; li a7,-1
    """, {5: 1234567 - 98765, 29: 1234567 ^ -98765, 13: -98765 >> 4}),
    "load_store_widths": (f"""
        li s0,{DATA}; li t0,0x8182F3F4
        sw t0,0(s0); sh t0,6(s0); sb t0,9(s0); sb t0,10(s0); sh t0,12(s0)
        lw a0,0(s0); lh a1,0(s0); lhu a2,0(s0); lb a3,3(s0); lbu a4,3(s0)
        lh a5,6(s0); lb a6,9(s0); lbu a7,10(s0); lw t1,4(s0); lw t2,8(s0)
    """, {10: 0x8182F3F4, 11: 0xFFFFF3F4, 12: 0xF3F4, 13: 0xFFFFFF81, 14: 0x81}),
    "branches_all_six": ("""
        li a0,-3; li a1,5; li s0,0
        beq a0,a0,L1;  addi s0,s0,100
        L1: bne a0,a1,L2;  addi s0,s0,100
        L2: blt a0,a1,L3;  addi s0,s0,100
        L3: bge a1,a0,L4;  addi s0,s0,100
        L4: bltu a1,a0,L5; addi s0,s0,100
        L5: bgeu a0,a1,L6; addi s0,s0,100
        L6: beq a0,a1,L7;  addi s0,s0,1
        L7: bne a0,a0,L8;  addi s0,s0,2
        L8: blt a1,a0,L9;  addi s0,s0,4
        L9: bge a0,a1,L10; addi s0,s0,8
        L10: bltu a0,a1,L11; addi s0,s0,16
        L11: bgeu a1,a0,L12; addi s0,s0,32
        L12: nop
    """, {8: 63}),
    "jumps_and_calls": ("""
        li a0,6; call triple; mv s1,a0; j end
        addi s2,x0,99            # skipped
        triple: add t0,a0,a0; add a0,t0,a0; ret
        end: auipc t1,0; jalr t2,12(t1); addi s3,x0,77   # jalr skips this addi
        addi s4,x0,5
    """, {9: 18, 19: 0, 20: 5}),
    "fibonacci": ("""
        li a0,10; li t0,0; li t1,1
        loop: beqz a0,done; add t2,t0,t1; mv t0,t1; mv t1,t2; addi a0,a0,-1; j loop
        done: mv a0,t0
    """, {10: 55}),
    "sum_1_to_100": ("""
        li t0,0; li t1,1; li t2,101
        l: add t0,t0,t1; addi t1,t1,1; bne t1,t2,l
        mv a0,t0
    """, {10: 5050}),
    "muldiv_edge_cases": ("""
        li a0,7; li a1,6; mul s0,a0,a1
        li a0,-7; li a1,2; div s1,a0,a1; rem s2,a0,a1; divu s3,a0,a1; remu s4,a0,a1
        li a0,0x80000000; li a1,-1; div s5,a0,a1; rem s6,a0,a1; mulh s7,a0,a1; mulhu s8,a0,a1; mulhsu s9,a0,a1
        li a0,5; li a1,0; div s10,a0,a1; divu s11,a0,a1; rem a2,a0,a1; remu a3,a0,a1
    """, {8: 42, 9: -3, 18: -1}),
    "bubble_sort": (f"""
        li s0,{DATA}; {_INIT}
        li s1,{len(_VALS)}
        outer: addi s1,s1,-1; beqz s1,fin; li t1,0; mv t2,s0
        inner: lw a0,0(t2); lw a1,4(t2); bge a1,a0,noswap; sw a1,0(t2); sw a0,4(t2)
        noswap: addi t2,t2,4; addi t1,t1,1; blt t1,s1,inner; j outer
        fin: lw a2,0(s0); lw a3,28(s0)
    """, {12: -15, 13: 22}),
    # --- hazard stress: back-to-back dependencies, load-use, branch right after load, store after load
    "raw_dependency_chain": ("""
        li t0,1; add t1,t0,t0; add t2,t1,t1; add t3,t2,t2; add t4,t3,t3; sub t5,t4,t0; xor t6,t5,t4
        add s2,t6,t6; add s3,s2,t6; add s4,s3,s2
    """, {7: 4, 28: 8, 29: 16, 30: 15}),
    "load_use_hazard": (f"""
        li s0,{DATA}; li t0,41; sw t0,0(s0)
        lw t1,0(s0); addi t2,t1,1; lw t3,0(s0); add t4,t3,t3; sw t4,4(s0); lw t5,4(s0); beq t5,t4,ok
        li a0,99; ok: li a1,1
    """, {7: 42, 29: 82, 11: 1, 10: 0}),
    "branch_after_load_and_flush": (f"""
        li s0,{DATA}; li t0,5; sw t0,0(s0); li s1,0
        lw t1,0(s0); bne t1,x0,taken; addi s1,s1,100; addi s1,s1,100
        taken: addi s1,s1,1; jal ra,fn; addi s1,s1,1000; j fin
        fn: addi s1,s1,10; ret
        fin: nop
    """, {9: 1011}),
}


def install(ns):
    """Register one cocotb test per program (plus random fuzz) in the caller's module namespace."""
    def make(name, src, exp):
        async def t(dut):
            await check_asm(dut, name, src, exp)
        t.__name__ = name
        return cocotb.test()(t)
    for name, (src, exp) in PROGRAMS.items():
        ns[name] = make(name, src, exp)

    async def random_programs_vs_reference(dut):
        await random_vs_reference(dut, 25, 30)

    async def random_hazard_stress(dut):
        await random_vs_reference(dut, 40, 4)
    ns["random_programs_vs_reference"] = cocotb.test()(random_programs_vs_reference)
    ns["random_hazard_stress"] = cocotb.test()(random_hazard_stress)
