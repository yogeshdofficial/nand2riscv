# [ch7.3.3 core] Main decoder + ALU decoder
import cocotb
from cocotb.triggers import Timer
from rvt import Check
from rvasm import assemble

TOP = "control_unit"
# alu_op: 0 ADD 1 SUB 2 AND 3 OR 4 XOR 5 SLT 6 SLTU 7 SLL 8 SRL 9 SRA   wb: 0 ALU 1 load 2 PC+4 3 imm
# imm_src: 0 I 1 S 2 B 3 J 4 U
CASES = {
    "add x1,x2,x3":   dict(reg_write=1, alu_op=0, alu_b_imm=0, wb=0),
    "sub x1,x2,x3":   dict(reg_write=1, alu_op=1),
    "and x1,x2,x3":   dict(reg_write=1, alu_op=2),   "or x1,x2,x3":  dict(alu_op=3),
    "xor x1,x2,x3":   dict(alu_op=4), "slt x1,x2,x3": dict(alu_op=5), "sltu x1,x2,x3": dict(alu_op=6),
    "sll x1,x2,x3":   dict(alu_op=7), "srl x1,x2,x3": dict(alu_op=8), "sra x1,x2,x3":  dict(alu_op=9),
    "addi x1,x2,-5":  dict(reg_write=1, alu_op=0, alu_b_imm=1, imm_src=0),
    "andi x1,x2,5":   dict(alu_op=2, alu_b_imm=1), "ori x1,x2,5": dict(alu_op=3), "xori x1,x2,5": dict(alu_op=4),
    "slti x1,x2,5":   dict(alu_op=5), "sltiu x1,x2,5": dict(alu_op=6),
    "slli x1,x2,3":   dict(alu_op=7), "srli x1,x2,3": dict(alu_op=8), "srai x1,x2,3": dict(alu_op=9),
    "mul x1,x2,x3":   dict(reg_write=1, is_muldiv=1, alu_b_imm=0),
    "divu x1,x2,x3":  dict(reg_write=1, is_muldiv=1),
    "lw x1,4(x2)":    dict(reg_write=1, mem_write=0, alu_b_imm=1, alu_op=0, wb=1, imm_src=0),
    "lbu x1,4(x2)":   dict(reg_write=1, wb=1),
    "sw x1,4(x2)":    dict(reg_write=0, mem_write=1, alu_b_imm=1, imm_src=1, alu_op=0),
    "sb x1,4(x2)":    dict(mem_write=1, reg_write=0),
    "beq x1,x2,L\nL:": dict(branch=1, reg_write=0, alu_a_pc=1, alu_b_imm=1, imm_src=2, alu_op=0),
    "bgeu x1,x2,L\nL:": dict(branch=1, imm_src=2),
    "jal x1,L\nL:":   dict(jump=1, reg_write=1, alu_a_pc=1, alu_b_imm=1, imm_src=3, wb=2),
    "jalr x1,4(x2)":  dict(jalr=1, reg_write=1, alu_a_pc=0, alu_b_imm=1, imm_src=0, wb=2),
    "lui x1,5":       dict(reg_write=1, imm_src=4, wb=3),
    "auipc x1,5":     dict(reg_write=1, alu_a_pc=1, alu_b_imm=1, imm_src=4, alu_op=0, wb=0),
    "ecall":          dict(halt=1, reg_write=0, mem_write=0, illegal=0),
    "ebreak":         dict(halt=1),
    "fence":          dict(halt=0, illegal=0, reg_write=0, mem_write=0),
}
IDLE = dict(reg_write=0, mem_write=0, branch=0, jump=0, jalr=0, is_muldiv=0)


@cocotb.test()
async def decode_every_instruction(dut):
    ck = Check()
    for src, want in CASES.items():
        w = assemble(src)[0]
        dut.opcode.value, dut.funct3.value, dut.funct7.value = w & 127, w >> 12 & 7, w >> 25
        await Timer(1, unit="ns")
        for sig, v in want.items():
            ck.eq(int(getattr(dut, sig).value), v, f"{src.splitlines()[0]!r}: {sig}")


@cocotb.test()
async def illegal_opcode_has_no_side_effects(dut):
    ck = Check()
    for opc in (0x00, 0x7F, 0x2F, 0x53):
        dut.opcode.value, dut.funct3.value, dut.funct7.value = opc, 0, 0
        await Timer(1, unit="ns")
        ck.eq(int(dut.illegal.value), 1, f"opcode {opc:#x} flagged illegal")
        for sig in ("reg_write", "mem_write", "branch", "jump", "jalr"):
            ck.eq(int(getattr(dut, sig).value), 0, f"opcode {opc:#x}: {sig} must be 0")
    ck.done()
