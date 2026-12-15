// [ch2.8.8 optional] 1:4 demultiplexer (tree of 1:2)
module dmux4 #(
    parameter W = 1
) (
    input  logic [W-1:0] d,
    input  logic [1:0]   s,
    output logic [W-1:0] y0, y1, y2, y3
);

    // TODO: implement 1:4 demultiplexer (tree of 1:2)

endmodule
