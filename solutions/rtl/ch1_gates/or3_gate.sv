// [ch1.5.10 optional] 3-input OR
module or3_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b, c,
    output logic [W-1:0] y
);
    logic [W-1:0] ab;
    or_gate #(
        W
    ) u_ab (
        .a,
        .b,
        .y(ab)
    );
    or_gate #(
        W
    ) u_y (
        .a (ab),
        .b (c),
        .y
    );
endmodule
