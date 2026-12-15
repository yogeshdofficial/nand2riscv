// [ch5.2.6 optional] Prefix (Kogge-Stone) adder: log2(N) levels of (G,P) combining
module prefix_adder #(
    parameter N = 32
) (
    input  logic [N-1:0] a, b,
    input  logic         cin,
    output logic [N-1:0] y,
    output logic         cout
);
    localparam L = $clog2(N);
    logic [N-1:0] g, p;
    logic [N-1:0] G[0:L];
    logic [N-1:0] P[0:L];
    assign g = a & b;
    assign p = a ^ b;

    // level 0: fold the carry-in into bit 0
    assign G[0][0] = g[0] | (p[0] & cin);
    assign P[0][0] = 1'b0;
    for (genvar i = 1; i < N; i++) begin : l0
        assign G[0][i] = g[i];
        assign P[0][i] = p[i];
    end

    for (genvar k = 0; k < L; k++) begin : lvl
        for (genvar i = 0; i < N; i++) begin : bit_i
            if (i >= (1 << k)) begin : comb
                assign G[k+1][i] = G[k][i] | (P[k][i] & G[k][i-(1<<k)]);
                assign P[k+1][i] = P[k][i] & P[k][i-(1<<k)];
            end else begin : pass
                assign G[k+1][i] = G[k][i];
                assign P[k+1][i] = P[k][i];
            end
        end
    end

    assign y[0] = p[0] ^ cin;
    for (genvar i = 1; i < N; i++) begin : sum
        assign y[i] = p[i] ^ G[L][i-1];
    end
    assign cout = G[L][N-1];
endmodule
