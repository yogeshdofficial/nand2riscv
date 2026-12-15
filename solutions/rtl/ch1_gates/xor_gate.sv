// [ch1.5.5 core] XOR = (a & ~b) | (~a & b)   (can be done in 4 NANDs: a nice exercise)
module xor_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a, b,
    output logic [W-1:0] y
);
    logic [W-1:0] na, nb, a_nb, na_b;
    not_gate #(W)
      u_na (.a, .y(na));
    not_gate #(W)
      u_nb (.a(b), .y(nb));
    and_gate #(
        W
    ) u_anb (
        .a,
        .b (nb),
        .y (a_nb)
    );
    and_gate #(
        W
    ) u_nab (
        .a (na),
        .b,
        .y (na_b)
    );
    or_gate #(
        W
    ) u_or (
        .a (a_nb),
        .b (na_b),
        .y
    );
endmodule
