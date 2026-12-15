// [ch2.8.9 optional] 1:8 demultiplexer
module dmux8 #(
    parameter W = 1
) (
    input  logic [W-1:0] d,
    input  logic [2:0]   s,
    output logic [W-1:0] y0, y1, y2, y3, y4, y5, y6, y7
);

    // TODO: implement 1:8 demultiplexer

endmodule
