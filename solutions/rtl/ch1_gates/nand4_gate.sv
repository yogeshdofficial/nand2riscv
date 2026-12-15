// [ch1.5.15 optional] 4-input NAND = NOT(AND4)
module nand4_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b, c, d,
    output logic [W-1:0] y
);
    logic [W-1:0] t;
    and4_gate #(
        W
    ) u_and (
        .a,
        .b,
        .c,
        .d,
        .y(t)
    );
    not_gate #(W)
      u_not (.a(t), .y);
endmodule
