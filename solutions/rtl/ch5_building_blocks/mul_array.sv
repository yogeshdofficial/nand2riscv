// [ch5.2.13 optional] Array multiplier: N partial products summed by a column of adders (combinational)
module mul_array #(
    parameter N = 8
) (
    input  logic [N-1:0]   a, b,
    output logic [2*N-1:0] p
);
    logic [2*N-1:0] pp[0:N-1];
    logic [2*N-1:0] sum[0:N];
    assign sum[0] = '0;
    for (genvar i = 0; i < N; i++) begin : row
        assign pp[i] = b[i] ? ({{N {1'b0}}, a} << i) : '0;
        ripple_adder #(
            2 * N
        ) u_add (
            .a    (sum[i]),
            .b    (pp[i]),
            .cin  (1'b0),
            .y    (sum[i+1]),
            .cout ()
        );
    end
    assign p = sum[N];
endmodule
