// [ch5.2.18 optional] Incrementer: y = a + 1, a chain of half adders (the carry ripples through)
module incrementer #(
    parameter N = 16
) (
    input  logic [N-1:0] a,
    output logic [N-1:0] y,
    output logic         cout
);
    logic [N:0] c;
    assign c[0] = 1'b1;
    for (genvar i = 0; i < N; i++) begin : bit_i
        half_adder
          u_ha (
            .a    (a[i]),
            .b    (c[i]),
            .s    (y[i]),
            .cout (c[i+1])
        );
    end
    assign cout = c[N];
endmodule
