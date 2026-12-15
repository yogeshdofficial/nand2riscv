// [ch1.5.9 optional] 3-input AND = AND(AND(a,b),c)
module and3_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b, c,
    output logic [W-1:0] y
);
    logic [W-1:0] ab;
    and_gate #(
        W
    ) u_ab (
        .a,
        .b,
        .y(ab)
    );
    and_gate #(
        W
    ) u_y (
        .a (ab),
        .b (c),
        .y
    );
endmodule
