// [ch5.2.1 optional] Half adder, built from gates: sum = a ^ b, cout = a & b
module half_adder (
    input  logic a, b,
    output logic s, cout
);
    xor_gate
      u_s (
        .a,
        .b,
        .y(s)
    );
    and_gate
      u_c (
        .a,
        .b,
        .y(cout)
    );
endmodule
