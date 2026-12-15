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
    always_comb begin
        reg_write = 0;
        mem_write = 0;
        branch    = 0;
        jump      = 0;
        jalr      = 0;
        alu_a_pc  = 0;
        alu_b_imm = 0;
        is_muldiv = 0;
        imm_src   = 3'd0;
        alu_op    = 4'd0;
        wb        = 2'd0;
        halt      = 0;
        illegal   = 0;

        case (opcode)
            7'b0000011: begin
                reg_write = 1;
                alu_b_imm = 1;
                wb        = 2'd1;
            end  // load
            7'b0100011: begin
                mem_write = 1;
                alu_b_imm = 1;
                imm_src   = 3'd1;
            end  // store
            7'b0110011: begin  // OP
                reg_write = 1;
                if (funct7 == 7'b0000001)
                    is_muldiv = 1;
                else
                    alu_op = alu_dec(funct3, funct7[5], 1'b1);
            end
            7'b0010011: begin  // OP-IMM
                reg_write = 1;
                alu_b_imm = 1;
                alu_op    = alu_dec(funct3, funct7[5], 1'b0);
            end
            7'b1100011: begin
                branch    = 1;
                alu_a_pc  = 1;
                alu_b_imm = 1;
                imm_src   = 3'd2;
            end
            7'b1101111: begin
                reg_write = 1;
                jump      = 1;
                alu_a_pc  = 1;
                alu_b_imm = 1;
                imm_src   = 3'd3;
                wb        = 2'd2;
            end  // JAL
            7'b1100111: begin
                reg_write = 1;
                jalr      = 1;
                alu_b_imm = 1;
                wb        = 2'd2;
            end  // JALR
            7'b0110111: begin
                reg_write = 1;
                imm_src   = 3'd4;
                wb        = 2'd3;
            end  // LUI
            7'b0010111: begin
                reg_write = 1;
                alu_a_pc  = 1;
                alu_b_imm = 1;
                imm_src   = 3'd4;
            end  // AUIPC
            7'b0001111: ;  // FENCE = nop
            7'b1110011: halt = 1;  // ECALL/EBREAK
            default:    illegal = 1;
        endcase
    end

    function automatic logic [3:0] alu_dec(
        input logic [2:0] f3,
        input logic f7b5,
        input logic is_r
    );
        case (f3)
            3'b000:  alu_dec = (is_r && f7b5) ? 4'd1 : 4'd0;  // SUB only for R-type
            3'b001:  alu_dec = 4'd7;
            3'b010:  alu_dec = 4'd5;
            3'b011:  alu_dec = 4'd6;
            3'b100:  alu_dec = 4'd4;
            3'b101:  alu_dec = f7b5 ? 4'd9 : 4'd8;
            3'b110:  alu_dec = 4'd3;
            default: alu_dec = 4'd2;
        endcase
    endfunction
endmodule
