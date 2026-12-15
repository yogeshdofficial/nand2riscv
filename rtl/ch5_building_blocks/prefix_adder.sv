// [ch5.2.6 optional] Prefix (Kogge-Stone) adder: log2(N) levels of (G,P) combining
module prefix_adder #(
    parameter N = 32
) (
    input  logic [N-1:0] a, b,
    input  logic         cin,
    output logic [N-1:0] y,
    output logic         cout
);

    // TODO: implement Prefix (Kogge-Stone) adder: log2(N) levels of (G,P) combining

endmodule
