// [ch5.2.2 optional] Full adder, built from two half adders and an OR gate
module full_adder (
    input  logic a, b, cin,
    output logic s, cout
);
    logic s1, c1, c2;
    half_adder
      u_h1 (
        .a,
        .b,
        .s    (s1),
        .cout (c1)
    );
    half_adder
      u_h2 (
        .a    (s1),
        .b    (cin),
        .s,
        .cout (c2)
    );
    or_gate
      u_or (
        .a (c1),
        .b (c2),
        .y (cout)
    );
endmodule
