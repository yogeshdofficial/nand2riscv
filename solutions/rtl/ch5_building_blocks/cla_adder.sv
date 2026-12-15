// [ch5.2.5 optional] Carry-lookahead adder: 4-bit lookahead blocks, ripple between blocks
module cla_adder #(
    parameter N = 32
) (
    input  logic [N-1:0] a, b,
    input  logic         cin,
    output logic [N-1:0] y,
    output logic         cout
);
    logic [N-1:0] g, p;
    logic [N/4:0] c;
    assign g = a & b;  // generate
    assign p = a ^ b;  // propagate
    assign c[0] = cin;

    for (genvar i = 0; i < N / 4; i++) begin : blk
        logic [3:0] gg, pp;
        logic       c1, c2, c3, c4;
        assign gg = g[4*i+:4];
        assign pp = p[4*i+:4];
        assign c1 = gg[0] | (pp[0] & c[i]);
        assign c2 = gg[1] | (pp[1] & gg[0]) | (pp[1] & pp[0] & c[i]);
        assign c3 = gg[2] | (pp[2] & gg[1]) | (pp[2] & pp[1] & gg[0])
                        | (pp[2] & pp[1] & pp[0] & c[i]);
        assign c4 = gg[3] | (pp[3] & gg[2]) | (pp[3] & pp[2] & gg[1])
                        | (pp[3] & pp[2] & pp[1] & gg[0]) | (pp[3] & pp[2] & pp[1] & pp[0] & c[i]);
        assign y[4*i+:4] = pp ^ {c3, c2, c1, c[i]};
        assign c[i+1] = c4;
    end
    assign cout = c[N/4];
endmodule
