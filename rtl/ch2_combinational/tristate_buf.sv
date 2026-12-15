// [ch2.6.1 optional] Tristate buffer: drives y when en, else high-impedance (Z)
module tristate_buf #(
    parameter W = 1
) (
    input  logic [W-1:0] a,
    input  logic         en,
    output tri [W-1:0]   y
);

    // TODO: implement Tristate buffer: drives y when en, else high-impedance (Z)

endmodule
