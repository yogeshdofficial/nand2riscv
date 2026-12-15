// [ch4.1.1 optional] Bitwise operators on W-bit buses (all gates at once)
module bitwise_ops #(
    parameter W = 32
) (
    input  logic [W-1:0] a, b,
    output logic [W-1:0] y_not, y_and, y_or, y_xor, y_nand, y_nor, y_xnor
);

    // TODO: implement Bitwise operators on W-bit buses (all gates at once)

endmodule
