// [ch5.2.11 optional] Rotator: bits that fall off one end re-enter at the other.  dir 0 = left, 1 = right
module rotator (
    input  logic [31:0] a,
    input  logic [4:0]  sh,
    input  logic        dir,
    output logic [31:0] y
);
    logic [63:0] dbl;
    assign dbl = {a, a};
    assign y = dir ? 32'(dbl >> sh) : 32'((dbl << sh) >> 32);
endmodule
