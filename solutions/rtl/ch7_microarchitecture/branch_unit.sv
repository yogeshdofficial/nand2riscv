// [ch7.3.2 core] Branch condition
module branch_unit (
    input  logic [31:0] a, b,
    input  logic [2:0]  f3,
    output logic        taken
);
    logic eq, lt, ltu;
    comparator
      u_cmp (
        .a,
        .b,
        .eq,
        .lt,
        .ltu
    );

    always_comb case (f3)
        3'b000:  taken = eq;
        3'b001:  taken = ~eq;
        3'b100:  taken = lt;
        3'b101:  taken = ~lt;
        3'b110:  taken = ltu;
        3'b111:  taken = ~ltu;
        default: taken = 1'b0;
    endcase
endmodule
