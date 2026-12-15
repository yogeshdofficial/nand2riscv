// [ch5.2.12 core] RV32I ALU (add/sub via add_sub, shifts via shifter)
//  op: 0 ADD  1 SUB  2 AND  3 OR  4 XOR  5 SLT  6 SLTU  7 SLL  8 SRL  9 SRA
module alu (
    input  logic [31:0] a, b,
    input  logic [3:0]  op,
    output logic [31:0] y,
    output logic        zero
);
    logic [31:0] sum, shifted;
    logic [1:0]  sh_op;
    assign sh_op = (op == 4'd7) ? 2'd0 : (op == 4'd8) ? 2'd1 : 2'd2;
    add_sub #(
        32
    ) u_as (
        .a,
        .b,
        .sub  (op == 4'd1),
        .y    (sum),
        .cout (),
        .ovf  ()
    );
    shifter
      u_sh (
        .a,
        .sh (b[4:0]),
        .op (sh_op),
        .y  (shifted)
    );

    always_comb case (op)
        4'd0:    y = sum;
        4'd1:    y = sum;
        4'd2:    y = a & b;
        4'd3:    y = a | b;
        4'd4:    y = a ^ b;
        4'd5:    y = {31'b0, $signed(a) < $signed(b)};
        4'd6:    y = {31'b0, a < b};
        4'd7:    y = shifted;
        4'd8:    y = shifted;
        4'd9:    y = shifted;
        default: y = 32'b0;
    endcase
    assign zero = (y == 32'b0);
endmodule
