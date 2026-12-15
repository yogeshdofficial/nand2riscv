// [ch5.2.9 optional] The book's textbook ALU with N Z C V flags.
//  ctrl: 000 ADD  001 SUB  010 AND  011 OR  101 SLT   (others -> 0)
module alu_flags #(
    parameter N = 32
) (
    input  logic [N-1:0] a, b,
    input  logic [2:0]   ctrl,
    output logic [N-1:0] y,
    output logic         n, z, c, v
);

    // TODO: implement The book's textbook ALU with N Z C V flags.

endmodule
