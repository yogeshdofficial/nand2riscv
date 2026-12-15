// [ch1.5.8 optional] XNOR = NOT(XOR)
module xnor_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b,
    output logic [W-1:0] y
);
    logic [W-1:0] x;
    xor_gate #(
        W
    ) u_xor (
        .a,
        .b,
        .y(x)
    );
    not_gate #(W)
      u_not (.a(x), .y);
endmodule
