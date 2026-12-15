// [ch1.5.5 core] XOR = (a & ~b) | (~a & b)   (can be done in 4 NANDs: a nice exercise)
module xor_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b,
    output logic [W-1:0] y
);

    // TODO: implement XOR = (a & ~b) | (~a & b)   (can be done in 4 NANDs: a nice exercise)

endmodule
