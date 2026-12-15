// [ch4.1.1 optional] Bitwise operators on W-bit buses (all gates at once)
module bitwise_ops #(
    parameter W = 32
) (
    input  logic [W-1:0] a, b,
    output logic [W-1:0] y_not, y_and, y_or, y_xor, y_nand, y_nor, y_xnor
);
    assign y_not = ~a;
    assign y_and = a & b;
    assign y_or = a | b;
    assign y_xor = a ^ b;
    assign y_nand = ~(a & b);
    assign y_nor = ~(a | b);
    assign y_xnor = ~(a ^ b);
endmodule
