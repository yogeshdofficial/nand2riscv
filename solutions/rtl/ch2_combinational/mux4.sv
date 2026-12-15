// [ch2.8.2 core] 4:1 mux = three 2:1 muxes (tree)
module mux4 #(
    parameter W     = 32,
    parameter GATES = 1
) (
    input  logic [W-1:0] d0, d1, d2, d3,
    input  logic [1:0]   s,
    output logic [W-1:0] y
);
    logic [W-1:0] lo, hi;
    mux2 #(
        W,
        GATES
    ) u_lo (
        .d0,
        .d1,
        .s (s[0]),
        .y (lo)
    );
    mux2 #(
        W,
        GATES
    ) u_hi (
        .d0 (d2),
        .d1 (d3),
        .s  (s[0]),
        .y  (hi)
    );
    mux2 #(
        W,
        GATES
    ) u_y (
        .d0 (lo),
        .d1 (hi),
        .s  (s[1]),
        .y
    );
endmodule
