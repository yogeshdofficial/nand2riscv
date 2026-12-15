// [ch1.5.11 optional] 3-input NAND = NOT(AND3)
module nand3_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b, c,
    output logic [W-1:0] y
);
    logic [W-1:0] t;
    and3_gate #(
        W
    ) u_and (
        .a,
        .b,
        .c,
        .y(t)
    );
    not_gate #(W)
      u_not (.a(t), .y);
endmodule
