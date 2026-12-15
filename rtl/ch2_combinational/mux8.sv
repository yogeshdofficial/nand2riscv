// [ch2.8.3 optional] 8:1 multiplexer = two 4:1 muxes + one 2:1
module mux8 #(
    parameter W = 32
) (
    input  logic [W-1:0] d0, d1, d2, d3, d4, d5, d6, d7,
    input  logic [2:0]   s,
    output logic [W-1:0] y
);

    // TODO: implement 8:1 multiplexer = two 4:1 muxes + one 2:1

endmodule
