// [ch7.3.3 core] Main decoder + ALU decoder
//  halt = ECALL/EBREAK, illegal = unknown opcode (no side effects when illegal)
module control_unit (
    input  logic [6:0] opcode,
    input  logic [2:0] funct3,
    input  logic [6:0] funct7,
    output logic       reg_write, mem_write, branch, jump, jalr,
    output logic       alu_a_pc, alu_b_imm, is_muldiv,
    output logic [2:0] imm_src,
    output logic [3:0] alu_op,
    output logic [1:0] wb,
    output logic       halt, illegal
);

    // TODO: implement Main decoder + ALU decoder

endmodule
