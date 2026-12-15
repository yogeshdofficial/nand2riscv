// [ch1.5.13 optional] 4-input AND (tree)
module and4_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b, c, d,
    output logic [W-1:0] y
);
    logic [W-1:0] ab, cd;
    and_gate #(
        W
    ) u_ab (
        .a,
        .b,
        .y(ab)
    );
    and_gate #(
        W
    ) u_cd (
        .a (c),
        .b (d),
        .y (cd)
    );
    and_gate #(
        W
    ) u_y (
        .a (ab),
        .b (cd),
        .y
    );
endmodule
