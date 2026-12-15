// [ch1.5.7 optional] NOR = NOT(OR)
module nor_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b,
    output logic [W-1:0] y
);
    logic [W-1:0] o;
    or_gate #(
        W
    ) u_or (
        .a,
        .b,
        .y(o)
    );
    not_gate #(W)
      u_not (.a(o), .y);
endmodule
