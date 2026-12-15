// [ch5.2.8 core] Comparator: eq / signed lt / unsigned ltu
module comparator (
    input  logic [31:0] a, b,
    output logic        eq, lt, ltu
);
    assign eq = (a == b);
    assign lt = ($signed(a) < $signed(b));
    assign ltu = (a < b);
endmodule
