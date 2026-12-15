// [ch1.5.14 optional] 4-input OR (tree)
module or4_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b, c, d,
    output logic [W-1:0] y
);
    logic [W-1:0] ab, cd;
    or_gate #(
        W
    ) u_ab (
        .a,
        .b,
        .y(ab)
    );
    or_gate #(
        W
    ) u_cd (
        .a (c),
        .b (d),
        .y (cd)
    );
    or_gate #(
        W
    ) u_y (
        .a (ab),
        .b (cd),
        .y
    );
endmodule
