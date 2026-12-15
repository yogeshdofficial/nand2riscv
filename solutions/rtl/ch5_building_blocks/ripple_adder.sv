// [ch5.2.3 optional] Ripple-carry adder: N full adders in a chain (delay grows linearly with N)
module ripple_adder #(
    parameter N = 32
) (
    input  logic [N-1:0] a, b,
    input  logic         cin,
    output logic [N-1:0] y,
    output logic         cout
);
    logic [N:0] c;
    assign c[0] = cin;
    for (genvar i = 0; i < N; i++) begin : bit_i
        full_adder
          u_fa (
            .a    (a[i]),
            .b    (b[i]),
            .cin  (c[i]),
            .s    (y[i]),
            .cout (c[i+1])
        );
    end
    assign cout = c[N];
endmodule
