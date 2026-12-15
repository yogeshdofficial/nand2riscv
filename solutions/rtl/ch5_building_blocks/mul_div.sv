// [ch5.2.20 core] RV32M multiply/divide (behavioural)
//  0 MUL  1 MULH  2 MULHSU  3 MULHU  4 DIV  5 DIVU  6 REM  7 REMU
module mul_div (
    input  logic [31:0] a, b,
    input  logic [2:0]  f3,
    output logic [31:0] y
);
    logic [63:0] a_s, a_u, b_s, b_u, ss, su, uu;
    assign a_s = {{32 {a[31]}}, a};
    assign b_s = {{32 {b[31]}}, b};
    assign a_u = {32'b0, a};
    assign b_u = {32'b0, b};
    assign ss = a_s * b_s;
    assign su = a_s * b_u;
    assign uu = a_u * b_u;

    logic b_zero, ovf;
    assign b_zero = (b == 32'b0);
    assign ovf = (a == 32'h8000_0000) && (b == 32'hFFFF_FFFF);

    always_comb case (f3)
        3'd0:
            y = ss[31:0];
        3'd1:
            y = ss[63:32];
        3'd2:
            y = su[63:32];
        3'd3:
            y = uu[63:32];
        3'd4:
            y = b_zero ? 32'hFFFF_FFFF : ovf ? a : 32'($signed(a) / $signed(b));
        3'd5:
            y = b_zero ? 32'hFFFF_FFFF : a / b;
        3'd6:
            y = b_zero ? a : ovf ? 32'b0 : 32'($signed(a) % $signed(b));
        default:
            y = b_zero ? a : a % b;
    endcase
endmodule
