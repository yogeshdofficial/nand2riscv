// [ch7.3.1 core] Immediate extender (I S B J U)
module imm_gen (
    input  logic [31:7] instr,
    input  logic [2:0]  src,
    output logic [31:0] imm
);
    always_comb case (src)
        3'd0:
            imm = {{20 {instr[31]}}, instr[31:20]};
        3'd1:
            imm = {{20 {instr[31]}}, instr[31:25], instr[11:7]};
        3'd2:
            imm = {{20 {instr[31]}}, instr[7], instr[30:25], instr[11:8], 1'b0};
        3'd3:
            imm = {{12 {instr[31]}}, instr[19:12], instr[20], instr[30:21], 1'b0};
        3'd4:
            imm = {instr[31:12], 12'b0};
        default:
            imm = 32'b0;
    endcase
endmodule
