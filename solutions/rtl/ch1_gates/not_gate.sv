// [ch1.5.2 core] NOT = NAND with both inputs tied together
module not_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a,
    output logic [W-1:0] y
);
    nand_gate #(
        W
    ) u_nand (
        .a,
        .b(a),
        .y
    );
endmodule
