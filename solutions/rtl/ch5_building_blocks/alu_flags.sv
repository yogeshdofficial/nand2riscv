// [ch5.2.9 optional] The book's textbook ALU with N Z C V flags.
//  ctrl: 000 ADD  001 SUB  010 AND  011 OR  101 SLT   (others -> 0)
module alu_flags #(
    parameter N = 32
) (
    input  logic [N-1:0] a, b,
    input  logic [2:0]   ctrl,
    output logic [N-1:0] y,
    output logic         n, z, c, v
);
    logic [N-1:0] sum;
    logic         cout, ovf, arith;
    add_sub #(
        N
    ) u_as (
        .a,
        .b,
        .sub (ctrl[0]),
        .y   (sum),
        .cout,
        .ovf
    );
    assign arith = (ctrl == 3'b000) | (ctrl == 3'b001) | (ctrl == 3'b101);

    always_comb case (ctrl)
        3'b000,
        3'b001:
            y = sum;
        3'b010:
            y = a & b;
        3'b011:
            y = a | b;
        3'b101:
            y = {{(N - 1) {1'b0}}, sum[N-1] ^ ovf};
        default:
            y = '0;
    endcase

    assign n = y[N-1];
    assign z = (y == '0);
    assign c = arith & cout;
    assign v = arith & ovf;
endmodule
