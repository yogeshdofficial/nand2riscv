// [ch5.2.12 core] RV32I ALU (add/sub via add_sub, shifts via shifter)
//  op: 0 ADD  1 SUB  2 AND  3 OR  4 XOR  5 SLT  6 SLTU  7 SLL  8 SRL  9 SRA
module alu (
    input  logic [31:0] a, b,
    input  logic [3:0]  op,
    output logic [31:0] y,
    output logic        zero
);

    // TODO: implement RV32I ALU (add/sub via add_sub, shifts via shifter)

endmodule
