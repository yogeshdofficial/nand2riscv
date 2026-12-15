// [ch4.1.2 optional] Reduction operators: AND/OR/XOR/NOR of all bits (nor = "is zero", ALU flag)
module reduce_ops #(
    parameter W = 32
) (
    input  logic [W-1:0] a,
    output logic         and_r, or_r, xor_r, nor_r
);
    assign and_r = &a;
    assign or_r = |a;
    assign xor_r = ^a;
    assign nor_r = ~|a;
endmodule
