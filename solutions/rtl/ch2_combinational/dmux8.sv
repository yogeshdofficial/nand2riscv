// [ch2.8.9 optional] 1:8 demultiplexer
module dmux8 #(
    parameter W = 1
) (
    input  logic [W-1:0] d,
    input  logic [2:0]   s,
    output logic [W-1:0] y0, y1, y2, y3, y4, y5, y6, y7
);
    logic [W-1:0] lo, hi;
    dmux2 #(
        W
    ) u_top (
        .d,
        .s  (s[2]),
        .y0 (lo),
        .y1 (hi)
    );
    dmux4 #(
        W
    ) u_lo (
        .d (lo),
        .s (s[1:0]),
        .y0,
        .y1,
        .y2,
        .y3
    );
    dmux4 #(
        W
    ) u_hi (
        .d  (hi),
        .s  (s[1:0]),
        .y0 (y4),
        .y1 (y5),
        .y2 (y6),
        .y3 (y7)
    );
endmodule
