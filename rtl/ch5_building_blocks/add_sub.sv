// [ch5.2.7 core] Adder/subtractor: y = a + b  or  a - b (= a + ~b + 1).  ovf = signed overflow
module add_sub #(
    parameter N = 32
) (
    input  logic [N-1:0] a, b,
    input  logic         sub,
    output logic [N-1:0] y,
    output logic         cout, ovf
);

    // TODO: implement Adder/subtractor: y = a + b  or  a - b (= a + ~b + 1).  ovf = signed o

endmodule
