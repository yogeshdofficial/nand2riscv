// [ch1.5.12 optional] 3-input NOR = NOT(OR3)
module nor3_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b, c,
    output logic [W-1:0] y
);
    logic [W-1:0] t;
    or3_gate #(
        W
    ) u_or (
        .a,
        .b,
        .c,
        .y(t)
    );
    not_gate #(W)
      u_not (.a(t), .y);
endmodule
