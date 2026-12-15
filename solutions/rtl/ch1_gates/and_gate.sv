// [ch1.5.3 core] AND = NOT(NAND)
module and_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b,
    output logic [W-1:0] y
);
    logic [W-1:0] n;
    nand_gate #(
        W
    ) u_nand (
        .a,
        .b,
        .y(n)
    );
    not_gate #(W)
      u_not (.a(n), .y);
endmodule
