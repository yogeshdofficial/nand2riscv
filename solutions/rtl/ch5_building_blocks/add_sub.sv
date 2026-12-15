// [ch5.2.7 core] Adder/subtractor: y = a + b  or  a - b (= a + ~b + 1).  ovf = signed overflow
module add_sub #(
    parameter N = 32
) (
    input  logic [N-1:0] a, b,
    input  logic         sub,
    output logic [N-1:0] y,
    output logic         cout, ovf
);
    logic [N-1:0] bb;
    assign bb = b ^ {N {sub}};
    adder #(
        N
    ) u_add (
        .a,
        .b   (bb),
        .cin (sub),
        .y,
        .cout
    );
    assign ovf = ~(a[N-1] ^ bb[N-1]) & (a[N-1] ^ y[N-1]);
endmodule
