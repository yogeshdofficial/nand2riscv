// [ch5.2.15 optional] Sequential restoring divider, unsigned, N cycles.
// Divide by zero gives q = all ones, r = a (exactly what RISC-V DIVU/REMU require).
module div_seq #(
    parameter N = 32
) (
    input  logic         clk, rst, start,
    input  logic [N-1:0] a, b,  // a / b
    output logic         busy, done,
    output logic [N-1:0] q, r
);

    // TODO: implement Sequential restoring divider, unsigned, N cycles.

endmodule
