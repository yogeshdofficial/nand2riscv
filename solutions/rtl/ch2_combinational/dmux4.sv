// [ch2.8.8 optional] 1:4 demultiplexer (tree of 1:2)
module dmux4 #(
    parameter W = 1
) (
    input  logic [W-1:0] d,
    input  logic [1:0]   s,
    output logic [W-1:0] y0, y1, y2, y3
);
    logic [W-1:0] lo, hi;
    dmux2 #(
        W
    ) u_top (
        .d,
        .s  (s[1]),
        .y0 (lo),
        .y1 (hi)
    );
    dmux2 #(
        W
    ) u_lo (
        .d  (lo),
        .s  (s[0]),
        .y0 (y0),
        .y1 (y1)
    );
    dmux2 #(
        W
    ) u_hi (
        .d  (hi),
        .s  (s[0]),
        .y0 (y2),
        .y1 (y3)
    );
endmodule
