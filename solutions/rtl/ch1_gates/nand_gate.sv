// [ch1.5.0 core] NAND, the primitive everything else is built from
module nand_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b,
    output logic [W-1:0] y
);
    for (genvar i = 0; i < W; i++) begin : bit_i
        nand (y[i], a[i], b[i]);
    end
endmodule
