// [ch1.5.4 core] OR = NAND(NOT a, NOT b)   (De Morgan)
module or_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b,
    output logic [W-1:0] y
);
    logic [W-1:0] na, nb;
    not_gate #(W)
      u_na (.a, .y(na));
    not_gate #(W)
      u_nb (.a(b), .y(nb));
    nand_gate #(
        W
    ) u_nand (
        .a (na),
        .b (nb),
        .y
    );
endmodule
