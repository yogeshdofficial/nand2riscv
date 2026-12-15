// [ch2.8.3 optional] 8:1 multiplexer = two 4:1 muxes + one 2:1
module mux8 #(
    parameter W = 32
) (
    input  logic [W-1:0] d0, d1, d2, d3, d4, d5, d6, d7,
    input  logic [2:0]   s,
    output logic [W-1:0] y
);
    logic [W-1:0] lo, hi;
    mux4 #(
        W
    ) u_lo (
        .d0,
        .d1,
        .d2,
        .d3,
        .s (s[1:0]),
        .y (lo)
    );
    mux4 #(
        W
    ) u_hi (
        .d0 (d4),
        .d1 (d5),
        .d2 (d6),
        .d3 (d7),
        .s  (s[1:0]),
        .y  (hi)
    );
    mux2 #(
        W
    ) u_y (
        .d0 (lo),
        .d1 (hi),
        .s  (s[2]),
        .y
    );
endmodule
