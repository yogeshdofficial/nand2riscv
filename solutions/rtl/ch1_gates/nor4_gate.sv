// [ch1.5.16 optional] 4-input NOR = NOT(OR4)
module nor4_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b, c, d,
    output logic [W-1:0] y
);
    logic [W-1:0] t;
    or4_gate #(
        W
    ) u_or (
        .a,
        .b,
        .c,
        .d,
        .y(t)
    );
    not_gate #(W)
      u_not (.a(t), .y);
endmodule
